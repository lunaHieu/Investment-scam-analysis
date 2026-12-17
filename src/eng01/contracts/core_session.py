"""Internal opt-in session transport; public EngineResponse is unchanged."""
from typing import Annotated, Literal
from pydantic import Field

from .schemas import Contract
from .case import CaseInput
from .shadow_routing import CaseRoutingResult, EvidenceRef


class CoreEvaluate(Contract):
    expected_version: Annotated[int, Field(strict=True, ge=0)]
    case_input: CaseInput


class CoreAnswer(Contract):
    expected_version: Annotated[int, Field(strict=True, ge=1)]
    question_id: Annotated[str, Field(min_length=1, max_length=160)]
    answer_value: Annotated[str, Field(min_length=1, max_length=10_000)]


class CoreReceipt(Contract):
    schema_version: Literal["core-session.1"] = "core-session.1"
    test_only: Literal[True] = True
    state_version: Annotated[int, Field(strict=True, ge=1)]
    result: CaseRoutingResult


class CoreEvidence(Contract):
    reference: "EvidenceRef"
    availability: Literal["AVAILABLE", "EXTERNAL"]
    matched_text: str | None


class CoreTargetDetails(Contract):
    target_id: str
    evidence: tuple[CoreEvidence, ...] = ()


class CoreTimeline(Contract):
    schema_version: Literal["core-timeline.1"] = "core-timeline.1"
    request_id: str
    state_version: Annotated[int, Field(strict=True, ge=1)]
    offset_unit: Literal["CODE_POINT"] = "CODE_POINT"
    receipt: CoreReceipt
    case_input: CaseInput
    targets: tuple[CoreTargetDetails, ...]
