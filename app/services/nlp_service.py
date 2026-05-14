"""Вызов NlpModel для текста заметки."""

from __future__ import annotations

from app.ml.protocols import NlpModel, NlpNoteInput


class NlpAnalysisService:
    def __init__(self, model: NlpModel) -> None:
        self._model = model

    def analyze(
        self,
        text: str,
        mood: int | None = None,
        energy: int | None = None,
    ) -> tuple[list[str], float | None]:
        factors, sentiment = self._model.analyze(
            NlpNoteInput(text=text, mood=mood, energy=energy),
        )
        return factors, sentiment
