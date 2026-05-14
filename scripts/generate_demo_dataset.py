"""
Генерация синтетического демо-датасета под ВКР (воспроизводимо, seed=42).
Пишет:
  data/demo/productivity_slots.csv
  data/demo/notes_labeled.csv
Запуск из корня репозитория: python scripts/generate_demo_dataset.py
"""

from __future__ import annotations

import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from app.ml.productivity_features import PRODUCTIVITY_FEATURE_NAMES, user_id_bucket  # noqa: E402

RNG = np.random.default_rng(42)

FACTORS = ["tired", "distracted", "productive", "stressed"]

RU_SNIPPETS: dict[str, list[str]] = {
    "tired": [
        "сильно устал к вечеру",
        "не выспался, голова тяжёлая",
        "сонливость и усталость",
    ],
    "distracted": [
        "много отвлекался на телефон",
        "прокрастинация и соцсети",
        "ютуб съел полдня",
    ],
    "productive": [
        "день вышел продуктивным",
        "много успел закрыть задач",
        "хороший фокус на работе",
        "Отлично, очень продуктивно",
        "супер, продуктивно по задачам",
        "всё отлично, много сделал",
    ],
    "stressed": [
        "стресс из-за дедлайна",
        "тревога что не успеваю",
        "нервы на пределе",
    ],
}


def _sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def make_productivity_rows(n_rows: int = 12_000) -> pd.DataFrame:
    # Детерминированные «пользователи» для воспроизводимого демо
    users = [uuid5(NAMESPACE_URL, f"focus-demo-user-{i}") for i in range(40)]
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 3, 1, tzinfo=timezone.utc)
    span = int((end - start).total_seconds() // 3600)

    rows: list[dict] = []
    for _ in range(n_rows):
        u = users[int(RNG.integers(0, len(users)))]
        off = int(RNG.integers(0, max(span, 1)))
        slot = (start + timedelta(hours=off)).replace(minute=0, second=0, microsecond=0)
        hour = slot.hour
        dow = slot.weekday()
        is_weekend = 1.0 if dow >= 5 else 0.0
        ub = user_id_bucket(u)

        completed_7 = float(RNG.poisson(4.0))
        completed_30 = float(max(completed_7, RNG.poisson(18.0)))
        cancelled_30 = float(RNG.poisson(1.5))
        avg_est = float(RNG.normal(45, 15))
        avg_act = float(RNG.normal(50, 20))
        ratio = float(RNG.uniform(0.2, 1.0))
        wellbeing_avg_7 = float(RNG.normal(9.0, 2.0))
        wellbeing_avg_30 = float(RNG.normal(8.5, 2.2))
        wellbeing_trend_7 = float(RNG.normal(0.0, 1.5))

        # Латентная «правда» демо: пик днём, выходные слабее, агрегаты слегка помогают
        logit = (
            -0.035 * (hour - 13) ** 2 / 10.0
            + 0.06 * (6 - dow)
            + 0.05 * (completed_7 / 12.0)
            + 0.45 * ub
            - 0.35 * is_weekend
            + float(RNG.normal(0, 0.35))
        )
        p = _sigmoid(logit)
        label = int(RNG.random() < p)

        rows.append(
            {
                "user_id": str(u),
                "slot_start_utc": slot.isoformat().replace("+00:00", "Z"),
                "hour": float(hour),
                "dow": float(dow),
                "is_weekend": is_weekend,
                "user_id_bucket": ub,
                "completed_last_7d": completed_7,
                "completed_last_30d": completed_30,
                "cancelled_last_30d": cancelled_30,
                "avg_estimated_minutes": max(5.0, avg_est),
                "avg_actual_minutes": max(0.0, avg_act),
                "actual_minutes_known_ratio": min(1.0, max(0.0, ratio)),
                "wellbeing_avg_7d": max(1.0, wellbeing_avg_7),
                "wellbeing_avg_30d": max(1.0, wellbeing_avg_30),
                "wellbeing_trend_7d": wellbeing_trend_7,
                "label": label,
            },
        )
    return pd.DataFrame(rows)


def make_notes_rows(n_rows: int = 600) -> pd.DataFrame:
    texts: list[str] = []
    labels = {k: [] for k in FACTORS}
    sentiments: list[float] = []

    for _ in range(n_rows):
        active = [k for k in FACTORS if RNG.random() < 0.45]
        if not active:
            active = [FACTORS[int(RNG.integers(0, len(FACTORS)))]]

        parts: list[str] = []
        for k in active:
            parts.append(RNG.choice(RU_SNIPPETS[k]))
        noise = " сегодня погода нормальная." if RNG.random() < 0.3 else ""
        text = ("; ".join(parts) + noise).strip()
        texts.append(text)

        for k in FACTORS:
            labels[k].append(1 if k in active else 0)

        # Грубая связь тональности с факторами (демо)
        s = 0.25 * labels["productive"][-1] - 0.35 * labels["stressed"][-1] - 0.2 * labels["tired"][-1]
        s += float(RNG.normal(0, 0.15))
        sentiments.append(max(-1.0, min(1.0, s)))

    data = {"text": texts, "sentiment": sentiments}
    for k in FACTORS:
        data[k] = labels[k]
    return pd.DataFrame(data)


def main() -> None:
    out_dir = REPO_ROOT / "data" / "demo"
    out_dir.mkdir(parents=True, exist_ok=True)

    prod = make_productivity_rows()
    # Проверка столбцов признаков
    for c in PRODUCTIVITY_FEATURE_NAMES:
        if c not in prod.columns:
            raise RuntimeError(f"нет колонки {c}")
    prod_path = out_dir / "productivity_slots.csv"
    prod.to_csv(prod_path, index=False)

    notes = make_notes_rows()
    notes_path = out_dir / "notes_labeled.csv"
    notes.to_csv(notes_path, index=False)

    print("Записано:", prod_path, "строк", len(prod))
    print("Записано:", notes_path, "строк", len(notes))


if __name__ == "__main__":
    main()
