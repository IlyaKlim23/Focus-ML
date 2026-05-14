"""Сборка маршрутов API v1."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import notes, productivity

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(productivity.router)
api_v1_router.include_router(notes.router)
