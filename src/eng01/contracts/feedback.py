"""Feedback and resolution contracts."""
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field

from .schemas import Contract

Category = Literal["INCORRECT_RESULT", "MISSING_CONTEXT", "OTHER"]
Conclusion = Literal["CONFIRMED", "CORRECTION_NEEDED", "INSUFFICIENT_EVIDENCE"]
Text = Annotated[str, Field(min_length=1, max_length=1000, pattern=r"\S")]


class FeedbackCreate(Contract):
    input_revision: Annotated[int, Field(strict=True, ge=1, le=2147483647)]
    category: Category
    note: Text


class FeedbackResolve(Contract):
    expected_revision: Annotated[int, Field(strict=True, ge=1, le=2147483647)]
    reason: Text
    conclusion: Conclusion


class FeedbackReceipt(Contract):
    feedback_id: UUID
    request_id: str
    p1_id: UUID
    input_revision: int
    category: Category
    note: str
    revision: int
    status: Literal["OPEN", "RESOLVED"]
    created_at: datetime
    reason: str | None
    conclusion: Conclusion | None
    reviewer_id: UUID | None
    resolved_at: datetime | None


class FeedbackPage(Contract):
    items: tuple[FeedbackReceipt, ...]
    next_cursor: UUID | None
