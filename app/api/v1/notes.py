"""POST /api/v1/analyze/note"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_nlp_service
from app.api.security import require_api_key
from app.schemas.notes import NoteAnalyzeRequest, NoteAnalyzeResponse
from app.services.nlp_service import NlpAnalysisService

router = APIRouter(
    prefix="/analyze",
    tags=["nlp"],
    dependencies=[Depends(require_api_key)],
)


@router.post(
    "/note",
    response_model=NoteAnalyzeResponse,
    response_model_by_alias=True,
)
def analyze_note(
    body: NoteAnalyzeRequest,
    svc: NlpAnalysisService = Depends(get_nlp_service),
) -> NoteAnalyzeResponse:
    factors, sentiment = svc.analyze(body.text, mood=body.mood, energy=body.energy)
    return NoteAnalyzeResponse(
        extracted_factors=factors,
        sentiment_score=sentiment,
    )
