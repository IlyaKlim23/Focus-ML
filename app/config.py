"""Настройки приложения из переменных окружения."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Если пусто или не задано — проверка API-ключа отключена (только для dev)
    api_key: str = Field(default="", validation_alias="ML_API_KEY")

    # Пути к артефактам; пусто — app/ml/paths.py (models/demo_*.joblib от корня репозитория)
    productivity_model_path: str = Field(
        default="",
        validation_alias="FOCUS_PRODUCTIVITY_MODEL_PATH",
    )
    nlp_model_path: str = Field(
        default="",
        validation_alias="FOCUS_NLP_MODEL_PATH",
    )

    # CORS: пустая строка — CORS выключен; иначе список origin через запятую
    cors_origins: str = Field(default="", validation_alias="CORS_ORIGINS")

    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")


@lru_cache
def get_settings() -> Settings:
    return Settings()
