"""Bounded Agent data contracts; trust is never caller-upgradable."""
from datetime import datetime
import unicodedata
from typing import Annotated, Literal
from pydantic import Field, StrictBool, StrictStr, model_validator
from .schemas import Contract
Identifier = Annotated[str, Field(min_length=1,max_length=160)]
AgentField = Literal["target","source","fee","actor","time","recipient","obligation"]
FactValue = StrictBool | Annotated[StrictStr,Field(min_length=1,max_length=10000)] | None

class AgentFactUpdate(Contract):
    action: Literal["ASSERT","CORRECT","RETRACT","UNKNOWN","SKIPPED"]
    target_id: Identifier
    field: AgentField
    value: FactValue = None
    fact_id: Identifier | None = None
    source_ids: Annotated[tuple[Identifier,...],Field(max_length=64)] = ()
    dependencies: Annotated[tuple[Identifier,...],Field(max_length=64)] = ()
    valid_until: datetime | None = None

    @model_validator(mode="after")
    def validate_action(self):
        if self.action in ("CORRECT","RETRACT") and self.fact_id is None:
            raise ValueError("Mutation requires fact_id")
        if self.action=="ASSERT" and self.fact_id is not None:
            raise ValueError("ASSERT cannot choose fact_id")
        if self.action in ("ASSERT","CORRECT") and self.value is None:
            raise ValueError("Value required")
        if self.action in ("RETRACT","UNKNOWN","SKIPPED") and self.value is not None:
            raise ValueError("Non-answer cannot supply value")
        if self.valid_until is not None and self.valid_until.utcoffset() is None:
            raise ValueError("Validity requires timezone")
        return self

class AgentFact(Contract):
    fact_id: Identifier
    owner_id: Identifier
    case_id: Identifier
    target_id: Identifier
    field: AgentField
    value: FactValue
    revision: Annotated[int,Field(strict=True,ge=1)]
    provenance: Literal["USER_REPORTED","USER_PROVIDED","SIMULATED","REFERENCE"] = "USER_REPORTED"
    verification_status: Literal["UNVERIFIED"] = "UNVERIFIED"
    status: Literal["ACTIVE","SUPERSEDED","RETRACTED"] = "ACTIVE"
    answer_status: Literal["SUPPLIED","UNKNOWN","SKIPPED"] = "SUPPLIED"
    origin: Literal["DECLARATION","ANSWER"] = "DECLARATION"
    projection_source_id: Identifier | None = None
    source_ids: tuple[Identifier,...] = ()
    dependencies: tuple[Identifier,...] = ()
    valid_until: datetime | None = None

class AgentState(Contract):
    schema_version: Literal["agent-state.1"] = "agent-state.1"
    owner_id: Identifier
    case_id: Identifier
    version: Annotated[int,Field(strict=True,ge=0)] = 0
    facts: tuple[AgentFact,...] = ()

    @model_validator(mode="after")
    def bound_facts(self):
        seen={}
        for f in self.facts:
            if (f.owner_id,f.case_id)!=(self.owner_id,self.case_id) or f.fact_id in seen or f.revision>self.version:
                raise ValueError("Fact scope/identity/version mismatch")
            if f.valid_until is not None and f.valid_until.utcoffset() is None:
                raise ValueError("Validity requires timezone")
            if any(d not in seen or seen[d].target_id!=f.target_id for d in f.dependencies):
                raise ValueError("Dependency missing, forward or foreign")
            seen[f.fact_id]=f
        return self

    def active_facts(self,*,now: datetime):
        if now.utcoffset() is None:
            raise ValueError("Clock requires timezone")
        active={}
        for f in self.facts:
            if (f.status=="ACTIVE" and (f.valid_until is None or f.valid_until>now)
                    and all(d in active for d in f.dependencies)):
                active[f.fact_id]=f
        return tuple(active.values())

    def conflict_fields(self,target_id,*,now):
        values={}
        for f in self.active_facts(now=now):
            if f.target_id==target_id and f.answer_status=="SUPPLIED":
                value=f.value
                if isinstance(value,str):
                    normalized=" ".join(unicodedata.normalize("NFC",value).casefold().split()).removesuffix(".")
                    if normalized in {"có","đúng","yes"}:value=True
                    elif normalized in {"không","không đúng","no"}:value=False
                values.setdefault(f.field,set()).add((type(value).__name__,value))
        return tuple(sorted(k for k,v in values.items() if len(v)>1))

class AgentStateDelta(Contract):
    state: AgentState
    invalidated_ids: tuple[Identifier,...] = ()

class ToolCallRequest(Contract):
    call_id: Identifier
    tool: Identifier
    case_id: Identifier
    target_id: Identifier
    revision: Annotated[int,Field(strict=True,ge=0)]
    snapshot_hash: Identifier
    deadline_ms: Annotated[int,Field(strict=True,ge=1,le=5000)]
    purpose: Identifier
    parameters: Annotated[tuple[tuple[Identifier,Identifier],...],Field(max_length=32)] = ()

class ToolResult(Contract):
    evidence_ids: tuple[Identifier,...] = ()
    reference_context: "CoreReferenceContext | None" = None

class ToolCallReceipt(Contract):
    request: ToolCallRequest
    status: Literal["OK","DENIED","CONFLICT","NOT_CONFIGURED","ERROR","TIMEOUT","STALE"]
    provenance: Literal["USER_PROVIDED","REFERENCE","UNVERIFIED"] = "UNVERIFIED"
    evidence_ids: tuple[Identifier,...] = ()
    reference_context: "CoreReferenceContext | None" = None
    elapsed_ms: Annotated[int,Field(strict=True,ge=0)] = 0
    adapter_calls_started: Annotated[int,Field(strict=True,ge=0,le=1)] = 0
    completion: Literal["COMPLETED","UNKNOWN"] = "COMPLETED"

from .shadow_routing import CoreReferenceContext
ToolResult.model_rebuild()
ToolCallReceipt.model_rebuild()

class CoreFactUpdate(Contract):
    expected_version: Annotated[int,Field(strict=True,ge=1)]
    operations: Annotated[tuple[AgentFactUpdate,...],Field(min_length=1,max_length=32)]
