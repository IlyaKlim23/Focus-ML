"""Загрузка обученного sklearn-пайплайна продуктивности (демо-артефакт)."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Sequence

import joblib
import numpy as np

from app.ml.productivity_features import build_feature_matrix
from app.ml.protocols import (
    ProductivityModel,
    ProductivityRequestContext,
    ProductivitySlotInput,
)

logger = logging.getLogger(__name__)


class SklearnProductivityModel(ProductivityModel):
    """Инференс: `predict_proba` положительного класса, зажато в [0, 1]."""

    def __init__(self, artifact_path: Path) -> None:
        self._path = artifact_path
        if not artifact_path.is_file():
            raise FileNotFoundError(
                f"Нет файла модели продуктивности: {artifact_path}. "
                f"Сгенерируйте датасет и выполните scripts/train_demo_models.py",
            )
        self._pipe = joblib.load(artifact_path)
        logger.info("Загружена модель продуктивности: %s", artifact_path)

    def predict_slots(
        self,
        slots: Sequence[ProductivitySlotInput],
        context: ProductivityRequestContext | None = None,
    ) -> list[float]:
        if not slots:
            return []
        x = build_feature_matrix(list(slots), context)
        expected_features = int(getattr(self._pipe, "n_features_in_", x.shape[1]))
        if x.shape[1] > expected_features:
            x = x[:, :expected_features]
        elif x.shape[1] < expected_features:
            pad = np.full((x.shape[0], expected_features - x.shape[1]), np.nan)
            x = np.concatenate([x, pad], axis=1)
        proba = self._pipe.predict_proba(x)
        if proba.ndim != 2 or proba.shape[1] < 2:
            raise RuntimeError("Ожидался бинарный классификатор с predict_proba (n, 2)")
        scores = np.clip(proba[:, 1], 0.0, 1.0)
        return [float(s) for s in scores]
