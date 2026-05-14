"""Проверки живости без авторизации (для оркестраторов)."""

from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/")
def root() -> dict[str, str]:
    """Корень: у FastAPI по умолчанию `/` даёт 404 — явная подсказка для браузера."""
    return {
        "service": "Focus ML Service",
        "health": "/health",
        "ready": "/ready",
        "docs": "/docs",
    }


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
def ready() -> dict[str, str]:
    """Готовность принимать трафик (заглушки всегда готовы)."""
    return {"status": "ready"}
