"""Authenticated intake assessments before model installation."""
from typing import Annotated, Literal, Self
from pydantic import Field, model_validator
from .schemas import AnalyzeRequest, Contract, EngineResponse, RuleId
from .source import Source


class AssessmentCreate(AnalyzeRequest):
    parent_request_id: Annotated[str, Field(min_length=1, max_length=160, pattern=r"^[A-Za-z0-9_-]+$")] | None = None
    expected_input_revision: Annotated[int, Field(strict=True, ge=1, le=2147483646)] | None = None

    @model_validator(mode="after")
    def parent_revision(self) -> Self:
        if (self.parent_request_id is None) != (self.expected_input_revision is None):
            raise ValueError("Parent and expected revision must be provided together")
        return self


class RuleCoverage(Contract):
    rule_id: RuleId
    implementation: Literal["PILOT", "STRUCTURE_ONLY", "UNIMPLEMENTED"]
    enabled: Literal[False]
    policy_eligible: Literal[False]
    state: Literal["DISABLED", "UNAVAILABLE"]
    reason: str


class IntakeAssessment(Contract):
    request_id: str
    parent_request_id: str | None
    input_revision: int
    state: Literal["CONTEXT_REVIEW_REQUIRED", "MODEL_UNAVAILABLE", "ABSTAINED"]
    gate1: Literal["UNDETERMINED", "PASSED_INPUT_SIZE", "INSUFFICIENT_CONTEXT"]
    guidance: str
    char_count: int
    word_count: int
    has_url: bool
    result: EngineResponse | None
    extractor_version: str | None = None
    rule_coverage: tuple[RuleCoverage, ...] = Field(
        default=(), description="Configured rule capabilities; not a per-request extraction outcome."
    )


class AssessmentDetail(Contract):
    assessment: IntakeAssessment
    sources: tuple[Source, ...]
