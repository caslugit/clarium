"""Esquemas Pydantic para coleta voluntária de feedback."""

from typing import Literal, Optional

from pydantic import BaseModel, Field

FeedbackRating = Literal["helpful", "false_positive", "missed_threat"]


class FeedbackRequest(BaseModel):
    """Payload de feedback voluntário vinculado a um analysis_id."""

    analysis_id: str = Field(..., min_length=10, max_length=64)
    rating: FeedbackRating
    comment: Optional[str] = Field(default=None, max_length=300)


class FeedbackResponse(BaseModel):
    """Confirmação de registro para curadoria humana."""

    status: str
    feedback_id: int
    message: str
