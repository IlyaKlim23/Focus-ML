from app.schemas.notes import NoteAnalyzeRequest, NoteAnalyzeResponse
from app.schemas.productivity import (
    ProductivityContextPayload,
    ProductivityPredictRequest,
    ProductivityPredictResponse,
    SlotScore,
)

__all__ = [
    "ProductivityContextPayload",
    "ProductivityPredictRequest",
    "ProductivityPredictResponse",
    "SlotScore",
    "NoteAnalyzeRequest",
    "NoteAnalyzeResponse",
]
