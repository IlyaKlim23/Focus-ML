"""Слияние самооценки настроения/энергии (1–5) с факторами и тональностью из текста."""

from __future__ import annotations


def _append_unique(out: list[str], key: str) -> None:
    if key not in out:
        out.append(key)


def merge_self_report(
    factors: list[str],
    sentiment: float | None,
    mood: int | None,
    energy: int | None,
) -> tuple[list[str], float | None]:
    """
    Эвристики дополнения к выводу по тексту:
    - энергия 1–2 → tired
    - настроение 1–2 → stressed
    - настроение ≥4 и энергия ≥4 → productive

    Тональность: среднее между регрессией по тексту (если есть) и шкалами mood/energy,
    отображёнными в [-1, 1] (1→-1, 3→0, 5→1).
    """
    out = list(factors)

    if energy is not None:
        if energy <= 2:
            _append_unique(out, "tired")
        if energy >= 4 and mood is not None and mood >= 4:
            _append_unique(out, "productive")

    if mood is not None:
        if mood <= 2:
            _append_unique(out, "stressed")
        if mood >= 4 and energy is not None and energy >= 4:
            _append_unique(out, "productive")

    parts: list[float] = []
    if sentiment is not None:
        parts.append(float(sentiment))
    if mood is not None:
        parts.append((float(mood) - 3.0) / 2.0)
    if energy is not None:
        parts.append((float(energy) - 3.0) / 2.0)

    final_sent: float | None = None
    if parts:
        final_sent = max(-1.0, min(1.0, sum(parts) / len(parts)))

    return out, final_sent
