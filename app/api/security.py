"""Проверка X-Api-Key или Authorization: Bearer для внутренних вызовов."""

from __future__ import annotations

import logging

from fastapi import Depends, HTTPException, Request, status

from app.config import Settings, get_settings

logger = logging.getLogger(__name__)

_no_key_warning_emitted = False


def _extract_credential(request: Request) -> str | None:
    api_key = request.headers.get("X-Api-Key")
    if api_key and api_key.strip():
        return api_key.strip()
    auth = request.headers.get("Authorization")
    if auth and auth.startswith("Bearer "):
        return auth.removeprefix("Bearer ").strip() or None
    return None


def require_api_key(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> None:
    expected = (settings.api_key or "").strip()
    if not expected:
        global _no_key_warning_emitted
        if not _no_key_warning_emitted:
            logger.warning(
                "ML_API_KEY не задан: проверка API-ключа отключена. "
                "Так нельзя в production — задайте переменную окружения.",
            )
            _no_key_warning_emitted = True
        return

    provided = _extract_credential(request)
    if provided != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
