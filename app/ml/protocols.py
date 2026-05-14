"""Контракты ML-слоя: сюда подключаются реальные модели вместо заглушек."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Sequence
from uuid import UUID


@dataclass
class ProductivityRequestContext:
    """
    Агрегаты пользователя на момент запроса (как шлёт .NET).
    None / отсутствие поля в JSON — пропуск; в пайплайне заполняется SimpleImputer.
    """

    completed_last_7d: float | None = None
    completed_last_30d: float | None = None
    cancelled_last_30d: float | None = None
    avg_estimated_minutes: float | None = None
    avg_actual_minutes: float | None = None
    actual_minutes_known_ratio: float | None = None
    wellbeing_avg_7d: float | None = None
    wellbeing_avg_30d: float | None = None
    wellbeing_trend_7d: float | None = None


@dataclass(frozen=True, slots=True)
class ProductivitySlotInput:
    """Один часовой слот для предсказания (UTC)."""

    user_id: UUID
    slot_start_utc: datetime


@dataclass(frozen=True, slots=True)
class NlpNoteInput:
    """Текст заметки и опциональная самооценка (как в клиенте Focus)."""

    text: str
    mood: int | None = None  # 1..5
    energy: int | None = None  # 1..5


class ProductivityModel(ABC):
    """Предсказание продуктивности для слота; score в [0, 1]."""

    @abstractmethod
    def predict_slots(
        self,
        slots: Sequence[ProductivitySlotInput],
        context: ProductivityRequestContext | None = None,
    ) -> list[float]:
        """Длина результата совпадает с len(slots)."""


class NlpModel(ABC):
    """Извлечение факторов и опционально тональность."""

    @abstractmethod
    def analyze(self, note: NlpNoteInput) -> tuple[list[str], float | None]:
        """Возвращает (факторы, sentiment или None)."""
