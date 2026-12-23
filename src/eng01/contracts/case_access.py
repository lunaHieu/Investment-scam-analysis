"""Owner and operations contracts."""
from datetime import datetime
from typing import Annotated

from pydantic import Field

from .schemas import Contract, DecisionStatus, Score


class CaseRename(Contract):
    label: Annotated[str, Field(max_length=100)]
    expected_revision: Annotated[int, Field(strict=True, ge=1, le=2147483647)]


class OwnedCase(Contract):
    request_id: str
    label: str
    metadata_revision: int


class CaseP1(Contract):
    decision_status: DecisionStatus
    calibrated_risk_score: Score | None
    policy_version: str


class CaseExport(OwnedCase):
    p1: CaseP1 | None


class CaseVerificationToken(Contract):
    token: str
    expires_at: datetime


class CaseDeletion(Contract):
    deleted: bool


class TokenRevocation(Contract):
    revoked: bool


class CaseOperations(Contract):
    owner_actions: int


class CaseHistoryItem(OwnedCase):
    created_at: datetime
    expires_at: datetime | None
    expired: bool
    input_revision: int
    p1: CaseP1 | None
    parent_request_id: str | None = None
    assessment_state: str | None = None


class CaseHistoryPage(Contract):
    items: tuple[CaseHistoryItem, ...]
    next_cursor: str | None
