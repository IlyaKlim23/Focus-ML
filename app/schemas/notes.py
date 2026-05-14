"""Схемы NLP по заметке."""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class NoteAnalyzeRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    text: Annotated[str, Field(min_length=0)]
    # Имена совпадают с camelCase в JSON (mood, energy)
    mood: Annotated[int | None, Field(default=None, ge=1, le=5)] = None
    energy: Annotated[int | None, Field(default=None, ge=1, le=5)] = None


class NoteAnalyzeResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    extracted_factors: Annotated[
        list[str],
        Field(validation_alias="extractedFactors", serialization_alias="extractedFactors"),
    ]
    sentiment_score: Annotated[
        float | None,
        Field(
            default=None,
            validation_alias="sentimentScore",
            serialization_alias="sentimentScore",
        ),
    ]
