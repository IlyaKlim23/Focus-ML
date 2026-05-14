"""Пути к артефактам относительно корня репозитория."""

from __future__ import annotations

from pathlib import Path

# app/ml/paths.py → родитель parents[2] = корень Focus-ML
REPO_ROOT: Path = Path(__file__).resolve().parents[2]

DEFAULT_PRODUCTIVITY_MODEL: Path = REPO_ROOT / "models" / "demo_productivity.joblib"
DEFAULT_NLP_MODEL: Path = REPO_ROOT / "models" / "demo_nlp.joblib"
