"""Internal opt-in session transport; public EngineResponse is unchanged."""
from typing import Annotated, Literal
from pydantic import Field

from .schemas import Contract
from .case import CaseInput
from .shadow_routing import CaseRoutingResult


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
