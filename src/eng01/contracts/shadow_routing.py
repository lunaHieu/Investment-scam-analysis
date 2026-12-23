"""Shadow v0.3 routing, gate, and trace contracts (offline, non-public API)."""
from typing import Literal, Self, Annotated
from pydantic import model_validator, Field

from .schemas import Contract
from .core_reference import CoreReferenceContext

GateStatus = Literal["PASS", "FAIL", "UNKNOWN", "SKIPPED_BY_POLICY"]
ProcessingStatus = Literal[
    "RUNNING", "NEEDS_INPUT", "COMPLETED", "UNAVAILABLE", "INCONCLUSIVE", "OUT_OF_SCOPE"
]
RiskLevel = Literal["LOW", "MEDIUM", "HIGH"]
RiskMaturity = Literal["PROVISIONAL", "FINAL"]
MlStatus = Literal["NOT_RUN", "VALID", "UNAVAILABLE", "INVALID_INPUT"]
ActionLifecycle = Literal["KEEP", "REPLACE", "REMOVE"]


class EvidenceRef(Contract):
    evidence_id: str
    source_id: str
    start: int
    end: int
    role: str | None = None
    provenance: str = "USER_PROVIDED"


class CoreScenarioFinding(Contract):
    rule_id: str
    state: Literal["MATCHED", "EXCLUDED", "UNKNOWN", "NOT_CONFIGURED",
                   "NOT_OBSERVED", "SKIPPED_BY_EXPERIMENT", "UNAVAILABLE"]
    target_id: str | None = None
    provenance: str
    reason: str
    evidence: tuple[EvidenceRef, ...] = ()
    reference_locators: tuple[str, ...] = ()


class CoreScenarioContext(Contract):
    schema_version: Literal["core-scenario.1"] = "core-scenario.1"
    profile: Literal["SCENARIO_DEMO"] = "SCENARIO_DEMO"
    demo_only: Literal[True] = True
    case_id: str
    snapshot_hash: str
    release_id: str
    release_sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    profile_sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    mock_bundle_sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")] | None = None
    findings: tuple[CoreScenarioFinding, ...] = ()


class GateResult(Contract):
    gate: Literal["M", "P", "L", "D"]
    status: GateStatus
    reason: str
    evidence_ids: tuple[str, ...] = ()
    version: str = "rb03-shadow-02"


class GatesSnapshot(Contract):
    M: GateResult
    P: GateResult
    L: GateResult
    D: GateResult


class ActionRecommendation(Contract):
    action_id: str
    target_id: str
    template_code: str
    message: str
    evidence_ids: tuple[str, ...]
    lifecycle: ActionLifecycle = "KEEP"
    policy_version: str = "rb03-shadow-02"
    advisory_only: bool = True


class ComponentVersions(Contract):
    extractor_version: str = "core-020-b1"
    rulebase_version: str = "rb03-shadow-02"
    policy_version: str = "rb03-shadow-02"
    ml_version: str | None = None
    calibration_version: str | None = None
    fusion_version: str | None = None
    kn_version: str | None = None
    agent_version: str | None = None


class TraceEvent(Contract):
    trace_id: str
    previous_event_id: str | None
    assessment_id: str
    target_id: str
    revision: int
    fact_version: int
    snapshot_hash: str
    step_code: str
    event_type: str
    reason: str
    config_version: str
    component_versions: ComponentVersions
    ml_calls: int = 0
    fusion_calls: int = 0
    agent_calls: int = 0
    kn_calls: int = 0
    turns_used: int = 0
    question_id: str | None = None
    evidence_ids: tuple[str, ...] = ()
    error_code: str | None = None


class TargetResult(Contract):
    target_id: str
    processing_status: ProcessingStatus
    processing_reason: str
    session_closed: bool = False
    risk_level: RiskLevel | None = None
    risk_maturity: RiskMaturity | None = None
    rb_score: int | None = None
    rb_level: RiskLevel | None = None
    ml_status: MlStatus = "NOT_RUN"
    ml_score: float | None = None
    fusion_proposed_level: RiskLevel | None = None
    disagreement: bool = False
    matched_rules: tuple[str, ...] = ()
    matched_combinations: tuple[str, ...] = ()
    missing_facts: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    gates: GatesSnapshot
    actions: tuple[ActionRecommendation, ...] = ()
    removed_actions: tuple[ActionRecommendation, ...] = ()
    pending_question_id: str | None = None
    pending_question_field: str | None = None
    pending_question_prompt: str | None = None
    reference_context: CoreReferenceContext | None = None
    explanation: str = ""
    explanation_fallback_used: bool = False


    @model_validator(mode="after")
    def reference_target_binding(self)->Self:
        if self.reference_context and self.reference_context.target_id!=self.target_id:
            raise ValueError("Foreign target reference")
        return self


class CaseRoutingResult(Contract):
    scenario_context: CoreScenarioContext | None = None
    case_id: str
    assessment_id: str
    revision: int
    fact_version: int
    snapshot_hash: str
    config_version: str
    processing_status: ProcessingStatus
    processing_reason: str
    session_closed: bool = False
    case_score: int | None = None
    case_level: RiskLevel | None = None
    turns_used: int = 0
    max_turns: int = 3
    targets: tuple[TargetResult, ...] = ()
    trace: tuple[TraceEvent, ...] = ()


    @model_validator(mode="after")
    def reference_snapshot_binding(self)->Self:
        if self.scenario_context:
            context = self.scenario_context
            targets = {t.target_id for t in self.targets}
            if context.snapshot_hash != self.snapshot_hash or context.case_id != self.case_id:
                raise ValueError("Foreign scenario snapshot")
            if any(f.target_id is not None and f.target_id not in targets for f in context.findings):
                raise ValueError("Foreign scenario target")
        if any(t.reference_context and t.reference_context.snapshot_hash!=self.snapshot_hash for t in self.targets):
            raise ValueError("Foreign snapshot reference")
        return self
