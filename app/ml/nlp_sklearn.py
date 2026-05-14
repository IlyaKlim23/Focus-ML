"""Загрузка демо NLP: мешок слов + multi-label + регрессия тональности."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import joblib

from app.ml.nlp_self_report import merge_self_report
from app.ml.protocols import NlpModel, NlpNoteInput

logger = logging.getLogger(__name__)

# Если классификатор не уверен (редкие формулировки вне обучающей синтетики) — не оставлять пустой список
_LEXICON_ORDER: list[tuple[str, re.Pattern[str]]] = [
    ("tired", re.compile(r"устал|не выспал|сонлив|вымотал|разбит", re.IGNORECASE)),
    ("distracted", re.compile(r"отвлек|соцсет|прокрастин|ютуб|телефон", re.IGNORECASE)),
    ("productive", re.compile(r"продуктив|отлично|супер|успел|фокус|много сделал", re.IGNORECASE)),
    ("stressed", re.compile(r"стресс|тревог|нерв|дедлайн", re.IGNORECASE)),
]


def _lexicon_factors(text: str) -> list[str]:
    if not text.strip():
        return []
    return [name for name, pat in _LEXICON_ORDER if pat.search(text)]


class SklearnNlpModel(NlpModel):
    """
    Артефакт — dict с ключами:
    vectorizer, clf (MultiOutputClassifier), sentiment_reg, factor_names, threshold.
    """

    def __init__(self, artifact_path: Path) -> None:
        self._path = artifact_path
        if not artifact_path.is_file():
            raise FileNotFoundError(
                f"Нет файла NLP-модели: {artifact_path}. "
                f"Запустите scripts/train_demo_models.py",
            )
        bundle: dict[str, Any] = joblib.load(artifact_path)
        self._vectorizer = bundle["vectorizer"]
        self._clf = bundle["clf"]
        self._sent_reg = bundle.get("sentiment_reg")
        self._factor_names: list[str] = list(bundle["factor_names"])
        self._threshold = float(bundle.get("threshold", 0.28))
        logger.info("Загружена NLP-модель: %s", artifact_path)

    def analyze(self, note: NlpNoteInput) -> tuple[list[str], float | None]:
        text = note.text or ""
        x = self._vectorizer.transform([text])
        factors_out: list[str] = []

        # MultiOutputClassifier: список predict_proba по каждой метке
        probas = self._clf.predict_proba(x)
        for i, name in enumerate(self._factor_names):
            p = probas[i]
            # shape (1, 2) для бинарного логиста
            if p.shape[1] >= 2:
                score = float(p[0, 1])
            else:
                score = float(p[0, 0])
            if score >= self._threshold:
                factors_out.append(name)

        if not factors_out:
            factors_out = _lexicon_factors(text)

        sentiment: float | None = None
        if self._sent_reg is not None:
            sentiment = float(self._sent_reg.predict(x)[0])
            sentiment = max(-1.0, min(1.0, sentiment))

        return merge_self_report(
            factors_out,
            sentiment,
            note.mood,
            note.energy,
        )
