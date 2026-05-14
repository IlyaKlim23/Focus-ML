"""Схемы API продуктивности: имена полей JSON — camelCase для System.Text.Json."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.ml.protocols import ProductivityRequestContext


class ProductivityContextPayload(BaseModel):
    """Опциональные агрегаты пользователя (как считает .NET). Все поля необязательны."""

    model_config = ConfigDict(populate_by_name=True)

    completed_last_7d: Annotated[
        float | None,
        Field(default=None, validation_alias="completedLast7d", serialization_alias="completedLast7d"),
    ]
    completed_last_30d: Annotated[
        float | None,
        Field(default=None, validation_alias="completedLast30d", serialization_alias="completedLast30d"),
    ]
    cancelled_last_30d: Annotated[
        float | None,
        Field(default=None, validation_alias="cancelledLast30d", serialization_alias="cancelledLast30d"),
    ]
    avg_estimated_minutes: Annotated[
        float | None,
        Field(default=None, validation_alias="avgEstimatedMinutes", serialization_alias="avgEstimatedMinutes"),
    ]
    avg_actual_minutes: Annotated[
        float | None,
        Field(default=None, validation_alias="avgActualMinutes", serialization_alias="avgActualMinutes"),
    ]
    actual_minutes_known_ratio: Annotated[
        float | None,
        Field(
            default=None,
            validation_alias="actualMinutesKnownRatio",
            serialization_alias="actualMinutesKnownRatio",
        ),
    ]
    wellbeing_avg_7d: Annotated[
        float | None,
        Field(default=None, validation_alias="wellbeingAvg7d", serialization_alias="wellbeingAvg7d"),
    ]
    wellbeing_avg_30d: Annotated[
        float | None,
        Field(default=None, validation_alias="wellbeingAvg30d", serialization_alias="wellbeingAvg30d"),
    ]
    wellbeing_trend_7d: Annotated[
        float | None,
        Field(default=None, validation_alias="wellbeingTrend7d", serialization_alias="wellbeingTrend7d"),
    ]

    def to_domain(self) -> ProductivityRequestContext:
        return ProductivityRequestContext(
            completed_last_7d=self.completed_last_7d,
            completed_last_30d=self.completed_last_30d,
            cancelled_last_30d=self.cancelled_last_30d,
            avg_estimated_minutes=self.avg_estimated_minutes,
            avg_actual_minutes=self.avg_actual_minutes,
            actual_minutes_known_ratio=self.actual_minutes_known_ratio,
            wellbeing_avg_7d=self.wellbeing_avg_7d,
            wellbeing_avg_30d=self.wellbeing_avg_30d,
            wellbeing_trend_7d=self.wellbeing_trend_7d,
        )


class ProductivityPredictRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    user_id: Annotated[UUID, Field(validation_alias="userId", serialization_alias="userId")]
    from_: Annotated[datetime, Field(validation_alias="from", serialization_alias="from")]
    to_: Annotated[datetime, Field(validation_alias="to", serialization_alias="to")]
    context: Annotated[
        ProductivityContextPayload | None,
        Field(default=None, validation_alias="context", serialization_alias="context"),
    ] = None


class SlotScore(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    slot_start: Annotated[
        datetime,
        Field(validation_alias="slotStart", serialization_alias="slotStart"),
    ]
    score: Annotated[float, Field(ge=0.0, le=1.0)]


class ProductivityPredictResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    scores: list[SlotScore]
