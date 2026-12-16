"""Versioned opt-in verification API."""
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field

from .schemas import Contract, Score

CtxCode = Literal["CTX_R01", "CTX_R02", "CTX_R03", "CTX_R04", "CTX_R05", "CTX_R06", "CTX_R07"]
AnswerCode = Literal["YES", "NO", "UNKNOWN", "SKIPPED"]


class VerificationStart(Contract):
    request_id: Annotated[str, Field(min_length=1, max_length=160)]


class VerificationChange(Contract):
    expected_revision: Annotated[int, Field(strict=True, ge=1)]


class VerificationAnswer(VerificationChange):
    code: CtxCode
    answer: AnswerCode


class VerificationQuestion(Contract):
    code: CtxCode
    prompt: str


class VerificationFact(Contract):
    code: CtxCode
    fact_id: UUID
    answer: AnswerCode
    source_id: UUID
    provenance: Literal["user_reported"] = "user_reported"
    verification_status: Literal["UNVERIFIED"] = "UNVERIFIED"


class VerificationReceipt(Contract):
    session_id: UUID
    revision: int
    input_revision: int
    status: Literal["ACTIVE", "COMPLETED", "EARLY_STOPPED", "CANCELLED"]
    policy_version: Literal["ctx-index-pilot-1"] = "ctx-index-pilot-1"
    score_type: Literal["heuristic_context_index"] = "heuristic_context_index"
    context_index: Score | None
    p1_score_ref: Score | None
    questions: tuple[VerificationQuestion, ...]
    facts: tuple[VerificationFact, ...]
