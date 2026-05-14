"""Общий порядок признаков для демо-модели продуктивности (обучение и инференс)."""

from __future__ import annotations

import math
from uuid import UUID

import numpy as np

from app.ml.protocols import ProductivityRequestContext, ProductivitySlotInput

# Порядок столбцов должен совпадать с train_demo_models.py / CSV
PRODUCTIVITY_FEATURE_NAMES: list[str] = [
    "hour",
    "dow",
    "is_weekend",
    "user_id_bucket",
    "completed_last_7d",
    "completed_last_30d",
    "cancelled_last_30d",
    "avg_estimated_minutes",
    "avg_actual_minutes",
    "actual_minutes_known_ratio",
    "wellbeing_avg_7d",
    "wellbeing_avg_30d",
    "wellbeing_trend_7d",
]


def user_id_bucket(user_id: UUID) -> float:
    """Детерминированный 0..1 из UUID для категориального сигнала без отдельного OHE в демо."""
    h = user_id.int % 10_007
    return h / 10_007.0


def build_feature_matrix(
    slots: list[ProductivitySlotInput],
    context: ProductivityRequestContext | None,
) -> np.ndarray:
    """Матрица (n_samples, n_features); пропуски — nan для SimpleImputer."""
    ctx = context or ProductivityRequestContext()
    uid = slots[0].user_id if slots else None
    ub = user_id_bucket(uid) if uid else math.nan

    def g(name: str) -> float:
        v = getattr(ctx, name)
        return float(v) if v is not None else math.nan

    rows: list[list[float]] = []
    for s in slots:
        dt = s.slot_start_utc
        hour = float(dt.hour)
        dow = float(dt.weekday())
        is_weekend = 1.0 if dt.weekday() >= 5 else 0.0
        rows.append(
            [
                hour,
                dow,
                is_weekend,
                ub,
                g("completed_last_7d"),
                g("completed_last_30d"),
                g("cancelled_last_30d"),
                g("avg_estimated_minutes"),
                g("avg_actual_minutes"),
                g("actual_minutes_known_ratio"),
                g("wellbeing_avg_7d"),
                g("wellbeing_avg_30d"),
                g("wellbeing_trend_7d"),
            ],
        )
    return np.asarray(rows, dtype=np.float64)
