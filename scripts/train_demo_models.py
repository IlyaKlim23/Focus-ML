"""
Обучение демо-моделей sklearn по CSV из data/demo/ и сохранение в models/.
Запуск из корня: python scripts/train_demo_models.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.multioutput import MultiOutputClassifier
from sklearn.pipeline import Pipeline

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from app.ml.productivity_features import PRODUCTIVITY_FEATURE_NAMES  # noqa: E402

FACTORS = ["tired", "distracted", "productive", "stressed"]


def train_productivity() -> None:
    csv_path = REPO_ROOT / "data" / "demo" / "productivity_slots.csv"
    if not csv_path.is_file():
        raise FileNotFoundError(f"Нет {csv_path} — сначала python scripts/generate_demo_dataset.py")

    df = pd.read_csv(csv_path)
    x = df[PRODUCTIVITY_FEATURE_NAMES].to_numpy(dtype=np.float64)
    y = df["label"].astype(int).to_numpy()

    pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            (
                "clf",
                LogisticRegression(max_iter=300, class_weight="balanced", random_state=42),
            ),
        ],
    )
    pipe.fit(x, y)

    out = REPO_ROOT / "models" / "demo_productivity.joblib"
    out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, out)
    print("Сохранено:", out)


def train_nlp() -> None:
    csv_path = REPO_ROOT / "data" / "demo" / "notes_labeled.csv"
    if not csv_path.is_file():
        raise FileNotFoundError(f"Нет {csv_path}")

    df = pd.read_csv(csv_path)
    texts = df["text"].astype(str).tolist()
    y = df[FACTORS].astype(int).to_numpy()
    y_sent = df["sentiment"].astype(float).to_numpy()

    vectorizer = CountVectorizer(ngram_range=(1, 2), max_features=2500, min_df=1)
    x = vectorizer.fit_transform(texts)

    base = LogisticRegression(max_iter=400, class_weight="balanced", random_state=42)
    clf = MultiOutputClassifier(base)
    clf.fit(x, y)

    sent_reg = Ridge(alpha=1.0)
    sent_reg.fit(x, y_sent)

    bundle = {
        "vectorizer": vectorizer,
        "clf": clf,
        "sentiment_reg": sent_reg,
        "factor_names": FACTORS,
        # Ниже 0.35 — меньше «пустых» ответов на коротких фразах вне синтетики
        "threshold": 0.28,
    }
    out = REPO_ROOT / "models" / "demo_nlp.joblib"
    joblib.dump(bundle, out)
    print("Сохранено:", out)


def main() -> None:
    train_productivity()
    train_nlp()


if __name__ == "__main__":
    main()
