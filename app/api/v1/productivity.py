"""POST /api/v1/predict/productivity"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_productivity_service
from app.api.security import require_api_key
from app.schemas.productivity import (
    ProductivityPredictRequest,
    ProductivityPredictResponse,
    SlotScore,
)
from app.services.productivity_service import ProductivityPredictionService

router = APIRouter(
    prefix="/predict",
    tags=["productivity"],
    dependencies=[Depends(require_api_key)],
)


@router.post(
    "/productivity",
    response_model=ProductivityPredictResponse,
    response_model_by_alias=True,
)
def predict_productivity(
    body: ProductivityPredictRequest,
    svc: ProductivityPredictionService = Depends(get_productivity_service),
) -> ProductivityPredictResponse:
    ctx = body.context.to_domain() if body.context is not None else None
    pairs = svc.predict_hourly(body.user_id, body.from_, body.to_, context=ctx)
    scores = [SlotScore(slot_start=s, score=v) for s, v in pairs]
    return ProductivityPredictResponse(scores=scores)
