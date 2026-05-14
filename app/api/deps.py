"""Внедрение сервисов: sklearn-модели из models/demo_*.joblib (или пути из env)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from app.config import get_settings
from app.ml.nlp_sklearn import SklearnNlpModel
from app.ml.paths import DEFAULT_NLP_MODEL, DEFAULT_PRODUCTIVITY_MODEL
from app.ml.productivity_sklearn import SklearnProductivityModel
from app.services import NlpAnalysisService, ProductivityPredictionService


def _resolve_model_path(configured: str, default: Path) -> Path:
    p = configured.strip()
    if not p:
        return default
    path = Path(p)
    if not path.is_absolute():
        return Path.cwd() / path
    return path


@lru_cache
def get_productivity_service() -> ProductivityPredictionService:
    settings = get_settings()
    path = _resolve_model_path(settings.productivity_model_path, DEFAULT_PRODUCTIVITY_MODEL)
    return ProductivityPredictionService(SklearnProductivityModel(path))


@lru_cache
def get_nlp_service() -> NlpAnalysisService:
    settings = get_settings()
    path = _resolve_model_path(settings.nlp_model_path, DEFAULT_NLP_MODEL)
    return NlpAnalysisService(SklearnNlpModel(path))
