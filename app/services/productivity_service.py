"""Оркестрация почасовой сетки и вызова ProductivityModel."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID

from app.ml.protocols import (
    ProductivityModel,
    ProductivityRequestContext,
    ProductivitySlotInput,
)


def _ensure_utc(dt: datetime) -> datetime:
    """Naive datetime считаем UTC (как в контракте API)."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _floor_hour_utc(dt: datetime) -> datetime:
    u = _ensure_utc(dt)
    return u.replace(minute=0, second=0, microsecond=0)


class ProductivityPredictionService:
    def __init__(self, model: ProductivityModel) -> None:
        self._model = model

    def predict_hourly(
        self,
        user_id: UUID,
        from_: datetime,
        to_: datetime,
        context: ProductivityRequestContext | None = None,
    ) -> list[tuple[datetime, float]]:
        start = _floor_hour_utc(from_)
        end = _ensure_utc(to_)
        if end <= start:
            return []

        slots: list[ProductivitySlotInput] = []
        cur = start
        while cur < end:
            slots.append(ProductivitySlotInput(user_id=user_id, slot_start_utc=cur))
            cur += timedelta(hours=1)

        raw = self._model.predict_slots(slots, context=context)
        if len(raw) != len(slots):
            raise RuntimeError("Модель вернула неверное число score")

        return [(s.slot_start_utc, float(score)) for s, score in zip(slots, raw, strict=True)]
