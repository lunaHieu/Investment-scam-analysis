"""Offline v0.3 CORE routing orchestrator (B2-B5) with trace, gates, budget, and replay."""
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field, fields, replace
from functools import wraps
from threading import RLock
from uuid import uuid4
from hashlib import sha256
import json
from typing import Literal, Protocol

from eng01.contracts import (
    ActionRecommendation, AgentState, ToolCallReceipt, CaseInput, CaseMessage, CaseRoutingResult, CaseSource,
    ComponentVersions, CoreReferenceContext, Explanation, GateResult, GatesSnapshot, MlStatus, ProcessingStatus,
    RiskLevel, RiskMaturity, Source, TargetResult, TraceEvent,
)
from eng01.domain import CoreCaseEvaluation, CoreTargetEvaluation, evaluate_core_case


@dataclass(frozen=True)
class RoutingConfig:
    config_version: str = "rb03-shadow-02"
    ml_enabled: bool = True
    ml_config_present: bool = True
    fusion_config_present: bool = True
    low_early_exit_authorized: bool = True
    medium_off_ml_finalize_authorized: bool = False
    disagreement_policy_approved: bool = False
    kn_required: bool = False
    model_version: str = "ml-stub-1"
    calibration_version: str = "cal-stub-1"
    fusion_version: str = "fusion-stub-1"
    agent_version: str = "agent-stub-1"
    kn_version: str = "v1"
    user_fields: tuple[str, ...] = ("actor", "time", "source", "recipient", "fee", "target", "obligation")


    def __post_init__(self):
        for spec in fields(self):
            value = getattr(self, spec.name)
            if spec.type is bool and type(value) is not bool:
                raise TypeError(f"{spec.name} requires an explicit boolean")
            if spec.type is str and not _text(value):
                raise ValueError(f"Missing version: {spec.name}")
        if not isinstance(self.user_fields, tuple) or not all(map(_text, self.user_fields)):
            raise ValueError("Invalid user field registry")


@dataclass(frozen=True)
class MlInputCheck:
    input_valid: bool
    reason: str = "OK"
    missing_user_field: str | None = None
    internal_error: bool = False


@dataclass(frozen=True)
class MlOutput:
    status: Literal["VALID", "TIMEOUT", "INVALID"]
    score: float | None = None
    model_version: str = "ml-stub-1"
    calibration_version: str = "cal-stub-1"
    error_code: str | None = None


@dataclass(frozen=True)
class FusionOutput:
    status: Literal["VALID", "ERROR", "ABSTAINED"]
    proposed_level: RiskLevel | None = None
    fusion_version: str = "fusion-stub-1"
    error_code: str | None = None


@dataclass(frozen=True)
class AgentOutput:
    status: Literal["SUFFICIENT", "NEEDS_INPUT", "CONFLICT", "ERROR"]
    proposed_question_field: str | None = None
    proposed_question_prompt: str | None = None
    missing_facts: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    evidence_ids: tuple[str, ...] = ()
    proposed_label: RiskLevel | None = None
    proposed_score: int | None = None
    downgrade_requested: bool = False
    downgrade_evidence_provenance: str = "SELF_DECLARED"
    error_code: str | None = None
    agent_version: str = "agent-stub-1"
    context_reasons: tuple[str, ...] = ()
    reference_context: CoreReferenceContext | None = None
    reference_calls: int = 0


@dataclass(frozen=True)
class KnOutput:
    status: Literal["VALID", "DEMO_ONLY", "ERROR"]
    source_id: str | None = None
    version: str | None = None
    supports_downgrade: bool = False
    error_code: str | None = None


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _validate_port(value, expected_type, config: RoutingConfig) -> None:
    """Treat an invalid adapter return exactly like a failed adapter call."""
    if not isinstance(value, expected_type):
        raise ValueError("Wrong port response type")
    if isinstance(value, MlInputCheck):
        if (type(value.input_valid) is not bool or type(value.internal_error) is not bool
                or not _text(value.reason)
                or (value.missing_user_field is not None
                    and (value.input_valid or value.missing_user_field not in config.user_fields
                         or value.reason not in ("MISSING", "MISSING_USER_FIELD",
                                                 f"MISSING_{str(value.missing_user_field).upper()}")))):
            raise ValueError("Invalid input check")
        return

    if value.error_code is not None and (not _text(value.error_code) or value.status in ("VALID", "SUFFICIENT")):
        raise ValueError("Inconsistent error code")
    if isinstance(value, MlOutput):
        valid = (value.status in ("VALID", "TIMEOUT", "INVALID")
                 and _text(value.model_version) and _text(value.calibration_version)
                 and (value.model_version, value.calibration_version)
                 == (config.model_version, config.calibration_version))
    elif isinstance(value, FusionOutput):
        valid = value.status in ("VALID", "ERROR", "ABSTAINED") and (value.status != "ABSTAINED" or (value.proposed_level is None and value.error_code == "MODEL_UNCERTAINTY")) and (
            value.status != "VALID" or value.proposed_level in ("LOW", "MEDIUM", "HIGH")
        ) and _text(value.fusion_version) and value.fusion_version == config.fusion_version
    elif isinstance(value, KnOutput):
        valid = (value.status in ("VALID", "DEMO_ONLY", "ERROR")
                 and type(value.supports_downgrade) is bool
                 and (value.version is None or _text(value.version))
                 and (value.status != "VALID" or (_text(value.source_id) and value.version == config.kn_version)))
    else:
        valid = (
            value.status in ("SUFFICIENT", "NEEDS_INPUT", "CONFLICT", "ERROR")
            and _text(value.agent_version) and value.agent_version == config.agent_version
            and (value.proposed_question_field is None or value.proposed_question_field in config.user_fields)
            and type(value.downgrade_requested) is bool
            and _text(value.downgrade_evidence_provenance)
            and all(isinstance(items, tuple) and all(map(_text, items))
                    for items in (value.missing_facts, value.conflicts, value.evidence_ids, value.context_reasons))
            and len(value.context_reasons) <= 64
            and all(len(reason) <= 256 for reason in value.context_reasons)
            and all(item is None or (_text(item) and value.status == "NEEDS_INPUT")
                    for item in (value.proposed_question_field, value.proposed_question_prompt))
        )
    if not valid:
        raise ValueError("Invalid port response")


class MlPort(Protocol):
    def check_input(self, target: CoreTargetEvaluation, snapshot_hash: str) -> MlInputCheck: ...
    def predict(self, target: CoreTargetEvaluation, snapshot_hash: str) -> MlOutput: ...


class FusionPort(Protocol):
    def fuse(self, target: CoreTargetEvaluation, ml_output: MlOutput, snapshot_hash: str) -> FusionOutput: ...


class AgentPort(Protocol):
    def review(
        self,
        target: CoreTargetEvaluation,
        *,
        provisional_level: RiskLevel,
        fusion_output: FusionOutput | None,
        kn_output: KnOutput | None,
        asked_fields: frozenset[str],
        turns_remaining: int,
        snapshot_hash: str,
    ) -> AgentOutput: ...


class KnPort(Protocol):
    def verify(self, target: CoreTargetEvaluation, snapshot_hash: str) -> KnOutput: ...


class ExplanationPort(Protocol):
    def render(self, target_result: TargetResult) -> str: ...


class DefaultExplanationPort:
    def render(self, target_result: TargetResult) -> str:
        level = target_result.risk_level or "UNKNOWN"
        return (
            f"Khoản {target_result.target_id}: trạng thái {target_result.processing_status} "
            f"({target_result.processing_reason}), mức {level}."
        )


def _visible_input(case: CaseInput, prefix: int | None, roles: Mapping[str, str] | None):
    if prefix is not None:
        if type(prefix) is not int or not 1 <= prefix <= len(case.messages or case.sources):
            raise ValueError("Invalid observed prefix")
        messages = case.messages[:prefix]
        ids = {m.source_id for m in messages}
        sources = (tuple(cs for cs in case.sources if cs.source.source_id in ids)
                   if messages else case.sources[:prefix])
        # Unordered auxiliary records cannot be assigned to an earlier prefix.
        case = case.model_copy(update=dict(messages=messages, sources=sources, events=(), web_snapshots=()))
    keys = ({key for m in case.messages for key in (m.message_id, m.speaker)}
            if case.messages else {f"msg_{cs.source.source_id}" for cs in case.sources})
    return case, {k: v for k, v in (roles or {}).items() if k in keys}


def _digest(*values) -> str:
    return sha256(json.dumps(values, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:32]


def _serialized(method):
    """Keep revision checks, turn allocation and receipt publication atomic per offline session."""
    @wraps(method)
    def run(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)
    return run


def _with_answer(case, answer, version):
    sources = {cs.source.source_id for cs in case.sources}
    nodes = ({m.message_id for m in case.messages} | {e.event_id for e in case.events}
             | {s.snapshot_id for s in case.web_snapshots})
    while f"ans_{version}" in sources or f"m_ans_{version}" in nodes:
        version += 1
    sid, mid = f"ans_{version}", f"m_ans_{version}"
    messages = case.messages or tuple(
        CaseMessage(message_id=f"msg_{cs.source.source_id}", source_id=cs.source.source_id)
        for cs in case.sources if cs.source.kind == "TEXT"
    )
    source = CaseSource(source=Source(source_id=sid, kind="TEXT", content=answer), provenance="USER_REPORTED")
    message = CaseMessage(message_id=mid, source_id=sid, speaker="Khách hàng")
    updated = CaseInput.model_validate({
        **case.model_dump(), "sources": (*case.sources, source), "messages": (*messages, message),
    })
    return updated, mid


def _p_gate_and_actions(
    target: CoreTargetEvaluation,
    prev_actions: tuple[ActionRecommendation, ...],
) -> tuple[GateResult, tuple[ActionRecommendation, ...], tuple[ActionRecommendation, ...]]:
    ev_ids = target.payment_evidence_ids or tuple(e.evidence_id for e in target.evidence)
    if target.has_immediate_payment and not target.retracted and (
        "FIN_R05" in target.matched_rules or "C01" in target.matched_combinations or "C02" in target.matched_combinations
    ):
        p_gate = GateResult(gate="P", status="PASS", reason="IMMEDIATE_TRANSFER_REQUIRED", evidence_ids=ev_ids)
        dest_key = "|".join((*sorted(target.obligations), *target.destination_keys)) or target.target_id
        action_id = f"act_{target.target_id}_{dest_key}"
        if not prev_actions:
            act = ActionRecommendation(
                action_id=action_id,
                target_id=target.target_id,
                template_code="PAUSE_AND_VERIFY_INDEPENDENTLY",
                message="Tạm dừng chuyển thêm và kiểm tra điều kiện rút qua kênh độc lập.",
                evidence_ids=ev_ids,
                lifecycle="KEEP",
            )
            return p_gate, (act,), ()
        prev = prev_actions[0]
        if prev.action_id == action_id:
            kept = prev.model_copy(update={"lifecycle": "KEEP", "evidence_ids": ev_ids})
            return p_gate, (kept,), ()
        replaced_old = prev.model_copy(update={"lifecycle": "REMOVE"})
        new_act = ActionRecommendation(
            action_id=action_id,
            target_id=target.target_id,
            template_code="PAUSE_AND_VERIFY_INDEPENDENTLY",
            message="Tạm dừng chuyển thêm cho đích mới và kiểm tra điều kiện rút qua kênh độc lập.",
            evidence_ids=ev_ids,
            lifecycle="REPLACE",
        )
        return p_gate, (new_act,), (replaced_old,)

    p_gate = GateResult(gate="P", status="FAIL", reason="NO_IMMEDIATE_PAYMENT", evidence_ids=ev_ids)
    removed = tuple(a.model_copy(update={"lifecycle": "REMOVE"}) for a in prev_actions)
    return p_gate, (), removed


def _render_explanation(
    target_result: TargetResult,
    explanation_port: ExplanationPort | None,
) -> TargetResult:
    port = explanation_port or DefaultExplanationPort()
    try:
        text = port.render(target_result)
        if isinstance(text,Explanation):
            from .core_llm_explanation import explanation_text
            return target_result.model_copy(update={"explanation":explanation_text(text),
                "explanation_fallback_used":text.generation_mode=="DETERMINISTIC_FALLBACK"})
        if not _text(text):
            raise ValueError("Empty explanation")
        return target_result.model_copy(update={"explanation": text, "explanation_fallback_used": False})
    except Exception:
        fallback = (
            f"[Dự phòng] Khoản {target_result.target_id}: {target_result.processing_status} "
            f"({target_result.processing_reason})."
        )
        return target_result.model_copy(update={"explanation": fallback, "explanation_fallback_used": True})


@dataclass
class CoreSession:
    """Stateful offline session supporting B2-B5 routing, budget, concurrency, and replay."""
    case_id: str
    owner_id: str
    config: RoutingConfig = field(default_factory=RoutingConfig)
    ml_port: MlPort | None = None
    fusion_port: FusionPort | None = None
    agent_port: AgentPort | None = None
    kn_port: KnPort | None = None
    explanation_port: ExplanationPort | None = None

    revision: int = 0
    fact_version: int = 0
    assessment_counter: int = 0
    turns_used: int = 0
    max_turns: int = 3
    session_closed: bool = False
    agent_state: AgentState | None = None
    agent_receipts: tuple[ToolCallReceipt, ...] = ()
    _agent_fact_transition: bool = field(default=False,init=False,repr=False)
    asked_keys: set[tuple[str, str]] = field(default_factory=set)
    pending_question: tuple[str, str, str] | None = None  # (target_id, field, question_id)
    idempotency_store: dict[tuple[str, str], tuple[str, CaseRoutingResult]] = field(default_factory=dict)
    last_result: CaseRoutingResult | None = None
    last_input_hash: str | None = None
    last_case_input: CaseInput | None = None
    last_speaker_roles: Mapping[str, str] | None = None
    message_target_hints: dict[str, str] = field(default_factory=dict)
    prev_actions_by_target: dict[str, tuple[ActionRecommendation, ...]] = field(default_factory=dict)
    removed_actions_by_target: dict[str, list[ActionRecommendation]] = field(default_factory=dict)
    trace: list[TraceEvent] = field(default_factory=list)
    _trace_seq: int = 0
    _session_id: str = field(default_factory=lambda: uuid4().hex, init=False, repr=False)
    _lock: RLock = field(default_factory=RLock, init=False, repr=False)
    _evaluation: CoreCaseEvaluation | None = field(default=None, init=False)
    _fusion: dict[str, FusionOutput] = field(default_factory=dict, init=False)
    _answers: dict[str, list[tuple[str, str]]] = field(default_factory=dict, init=False, repr=False)
    _questions: dict[str, tuple[str, str, str]] = field(default_factory=dict, init=False)

    def __post_init__(self):
        if type(self.max_turns) is not int or not 0 <= self.max_turns <= 3:
            raise ValueError("Session budget must be between zero and three")
        if type(self.turns_used) is not int or not 0 <= self.turns_used <= self.max_turns:
            raise ValueError("Invalid initial turn count")

    def _require_assessment(self):
        if self.last_result is None:
            raise ValueError("NO_ACTIVE_ASSESSMENT")

    def _evaluate_domain(self, case, **kwargs):
        if self.agent_state is not None:
            from .agent_runtime import current_projection_input
            case=current_projection_input(self,case)
        return evaluate_core_case(case, **kwargs)

    def _input_digest(self, case, roles, hints, out_of_scope=False, extraction_error=False):
        return _digest(case.model_dump(mode="json"), roles, hints, asdict(self.config),
                       out_of_scope, extraction_error)

    def _append_trace(
        self,
        *,
        assessment_id: str,
        target_id: str,
        snapshot_hash: str,
        step_code: str,
        event_type: str,
        reason: str,
        versions: ComponentVersions,
        ml_calls: int = 0,
        fusion_calls: int = 0,
        agent_calls: int = 0,
        kn_calls: int = 0,
        question_id: str | None = None,
        evidence_ids: tuple[str, ...] = (),
        error_code: str | None = None,
    ) -> None:
        self._trace_seq += 1
        prev_id = self.trace[-1].trace_id if self.trace else None
        self.trace.append(
            TraceEvent(
                trace_id=f"tr-{self._trace_seq}",
                previous_event_id=prev_id,
                assessment_id=assessment_id,
                target_id=target_id,
                revision=self.revision,
                fact_version=self.fact_version,
                snapshot_hash=snapshot_hash,
                step_code=step_code,
                event_type=event_type,
                reason=reason,
                config_version=self.config.config_version,
                component_versions=versions,
                ml_calls=ml_calls,
                fusion_calls=fusion_calls,
                agent_calls=agent_calls,
                kn_calls=kn_calls,
                turns_used=self.turns_used,
                question_id=question_id,
                evidence_ids=evidence_ids,
                error_code=error_code,
            )
        )

    def _record_rejection(
        self,
        *,
        owner_id: str,
        step_code: str,
        event_type: str,
        reason: str,
        target_id: str = "CASE",
    ) -> CaseRoutingResult:
        if owner_id != self.owner_id:
            self._append_trace(
                assessment_id=self.last_result.assessment_id if self.last_result else "asm-0",
                target_id=target_id,
                snapshot_hash=self.last_result.snapshot_hash if self.last_result else "none",
                step_code="ACCESS_DENIED",
                event_type="ACCESS_DENIED",
                reason="OWNER_MISMATCH",
                versions=ComponentVersions(policy_version=self.config.config_version),
            )
            raise PermissionError("ACCESS_DENIED")
        self._append_trace(
            assessment_id=self.last_result.assessment_id if self.last_result else "asm-0",
            target_id=target_id,
            snapshot_hash=self.last_result.snapshot_hash if self.last_result else "none",
            step_code=step_code,
            event_type=event_type,
            reason=reason,
            versions=ComponentVersions(policy_version=self.config.config_version),
        )
        assert self.last_result is not None
        return self.last_result.model_copy(update={"trace": tuple(self.trace)})

    @_serialized
    def classifier_case(self, snapshot_hash):
        """Resolve input only for the currently evaluated snapshot."""
        if self.last_input_hash and snapshot_hash == _digest(self.last_input_hash, self.fact_version):
            return self.last_case_input
        return None

    def evaluate_case(
        self,
        case: CaseInput,
        *,
        owner_id: str,
        speaker_roles: Mapping[str, str] | None = None,
        prefix_count: int | None = None,
        out_of_scope: bool = False,
        extraction_error: bool = False,
        reopen: bool = False,
        reopen_authorized: bool = False,
        defer_display: bool = False,
    ) -> CaseRoutingResult:
        if owner_id != self.owner_id:
            return self._record_rejection(owner_id=owner_id, step_code="ACCESS_DENIED", event_type="ACCESS_DENIED", reason="OWNER_MISMATCH")
        if case.case_id != self.case_id:
            if self.last_result is not None:
                return self._record_rejection(
                    owner_id=owner_id, step_code="CASE_MISMATCH", event_type="CASE_MISMATCH", reason="CASE_ID_MISMATCH",
                )
            self._append_trace(
                assessment_id="asm-0", target_id="CASE", snapshot_hash="none",
                step_code="CASE_MISMATCH", event_type="CASE_MISMATCH", reason="CASE_ID_MISMATCH",
                versions=ComponentVersions(policy_version=self.config.config_version),
            )
            return CaseRoutingResult(
                case_id=self.case_id, assessment_id="asm-0", revision=self.revision,
                fact_version=self.fact_version, snapshot_hash="none",
                config_version=self.config.config_version,
                processing_status="UNAVAILABLE", processing_reason="CASE_ID_MISMATCH",
                turns_used=self.turns_used, targets=(), trace=tuple(self.trace),
            )
        case, speaker_roles = _visible_input(case, prefix_count, speaker_roles)
        previous = self.last_case_input
        prior_keys = ({key for m in previous.messages for key in (m.message_id, m.speaker)}
                      if previous and previous.messages else
                      {f"msg_{cs.source.source_id}" for cs in previous.sources} if previous else set())
        old_roles = {k: v for k, v in (self.last_speaker_roles or {}).items() if k in prior_keys}
        new_roles = {k: v for k, v in (speaker_roles or {}).items() if k in prior_keys}
        append_only = bool(previous
            and case.sources[:len(previous.sources)] == previous.sources
            and case.messages[:len(previous.messages)] == previous.messages
            and case.events == previous.events and case.web_snapshots == previous.web_snapshots
            and old_roles == new_roles)
        hints = dict(self.message_target_hints) if append_only or self._agent_fact_transition else {}
        if self.agent_state is not None and previous and not append_only and not self._agent_fact_transition:
            self.agent_state=self.agent_state.model_copy(update={
                "version":self.agent_state.version+1,
                "facts":tuple(f.model_copy(update={"status":"RETRACTED"}) for f in self.agent_state.facts)})
            self.agent_receipts=()
        content_hash = self._input_digest(case, speaker_roles, hints, out_of_scope, extraction_error)
        if self.session_closed:
            if not reopen or self.last_input_hash == content_hash:
                return self._record_rejection(owner_id=owner_id, step_code="CLOSED", event_type="CLOSED", reason="SESSION_CLOSED")
            if not reopen_authorized:
                return self._record_rejection(owner_id=owner_id, step_code="CLOSED", event_type="REOPEN_DENIED", reason="REOPEN_NOT_AUTHORIZED")
            self.session_closed = False
            self._append_trace(
                assessment_id=f"asm-{self.assessment_counter + 1}",
                target_id="CASE",
                snapshot_hash="reopen",
                step_code="REOPEN",
                event_type="REOPEN",
                reason="OWNER_REOPEN_WITH_NEW_EVIDENCE",
                versions=ComponentVersions(policy_version=self.config.config_version),
            )

        if self.last_input_hash == content_hash and self.last_result is not None:
            if self._questions and not self.pending_question and not defer_display:
                results = list(self.last_result.targets)
                self._display_next(results, self.last_result.assessment_id, self.last_result.snapshot_hash)
                status, reason, _ = _aggregate_case_status(results)
                self.last_result = self.last_result.model_copy(update=dict(
                    targets=tuple(_render_explanation(t, self.explanation_port) if t.pending_question_id else t
                                  for t in results),
                    processing_status=status, processing_reason=reason, trace=tuple(self.trace),
                    turns_used=self.turns_used,
                ))
            return self.last_result.model_copy(update={"trace": tuple(self.trace)})

        if self.pending_question is not None:
            pq_target, pq_field, pq_qid = self.pending_question
            self._append_trace(
                assessment_id=f"asm-{self.assessment_counter + 1}",
                target_id=pq_target,
                snapshot_hash=self.last_result.snapshot_hash if self.last_result else "none",
                step_code="INVALIDATE",
                event_type="INVALIDATE",
                reason=f"SUPERSEDED_BY_NEW_FACT:{pq_field}",
                versions=ComponentVersions(policy_version=self.config.config_version),
                question_id=pq_qid,
            )
            self.pending_question = None

        self.revision += 1
        self.fact_version += 1
        self.assessment_counter += 1
        assessment_id = f"asm-{self.assessment_counter}"
        self.message_target_hints = hints
        for tid, (question_field, _, _) in self._questions.items():
            self._append_trace(
                assessment_id=assessment_id, target_id=tid, snapshot_hash=self.last_result.snapshot_hash,
                step_code="INVALIDATE", event_type="INVALIDATE", reason=f"SUPERSEDED_QUEUE:{question_field}",
                versions=ComponentVersions(policy_version=self.config.config_version),
            )
        self._questions.clear()
        if not append_only:
            self._answers.clear()
        self._fusion.clear()
        self.last_case_input = case
        self.last_speaker_roles = speaker_roles
        self.last_input_hash = content_hash
        snap_hash = _digest(content_hash, self.fact_version)

        evaluation: CoreCaseEvaluation = self._evaluate_domain(
            case,
            speaker_roles=speaker_roles,
            message_target_hints=self.message_target_hints,
            out_of_scope=out_of_scope,
            extraction_error=extraction_error,
        )

        versions = ComponentVersions(policy_version=self.config.config_version)
        if not evaluation.extraction_ok:
            self._append_trace(
                assessment_id=assessment_id, target_id="CASE", snapshot_hash=snap_hash,
                step_code="07a", event_type="EXTRACTION_ERROR", reason="EXTRACTION_LOST_CORE_EVIDENCE",
                versions=versions, error_code="EXTRACTION_ERROR",
            )
            result = CaseRoutingResult(
                case_id=case.case_id, assessment_id=assessment_id, revision=self.revision,
                fact_version=self.fact_version, snapshot_hash=snap_hash,
                config_version=self.config.config_version,
                processing_status="UNAVAILABLE", processing_reason="EXTRACTION_ERROR",
                turns_used=self.turns_used, targets=(), trace=tuple(self.trace),
            )
            self.last_result = result
            return result

        if not evaluation.in_scope:
            self._append_trace(
                assessment_id=assessment_id, target_id="CASE", snapshot_hash=snap_hash,
                step_code="01b", event_type="OUT_OF_SCOPE", reason="OUT_OF_SCOPE",
                versions=versions,
            )
            oos_target = TargetResult(
                target_id="DEFAULT_TARGET",
                processing_status="OUT_OF_SCOPE",
                processing_reason="OUT_OF_SCOPE",
                session_closed=True,
                risk_level=None,
                risk_maturity=None,
                gates=GatesSnapshot(
                    M=GateResult(gate="M", status="SKIPPED_BY_POLICY", reason="OUT_OF_SCOPE"),
                    P=GateResult(gate="P", status="FAIL", reason="OUT_OF_SCOPE"),
                    L=GateResult(gate="L", status="FAIL", reason="OUT_OF_SCOPE"),
                    D=GateResult(gate="D", status="SKIPPED_BY_POLICY", reason="OUT_OF_SCOPE"),
                ),
            )
            result = CaseRoutingResult(
                case_id=case.case_id, assessment_id=assessment_id, revision=self.revision,
                fact_version=self.fact_version, snapshot_hash=snap_hash,
                config_version=self.config.config_version,
                processing_status="OUT_OF_SCOPE", processing_reason="OUT_OF_SCOPE",
                session_closed=True, turns_used=self.turns_used, targets=(oos_target,), trace=tuple(self.trace),
            )
            self.session_closed = True
            self.last_result = result
            return result

        return self._finish(evaluation, assessment_id, snap_hash, defer_display=defer_display)

    def _finish(self, evaluation, assessment_id, snap_hash, *, answered=None, unchanged=False, context_only=False, defer_display=False):
        self._evaluation = evaluation
        prior = {t.target_id: t for t in self.last_result.targets} if answered else {}
        target_results = []
        for target in evaluation.targets:
            old = prior.get(target.target_id)
            if target.target_id in self._answers:
                target = replace(target, reported_answers=tuple(self._answers[target.target_id]))
            if old and target.target_id != answered:
                tr = old
            elif (unchanged or context_only) and old and old.ml_status != "INVALID_INPUT":
                tr = self._run_agent_and_finalize(
                    target, assessment_id=assessment_id, snap_hash=snap_hash,
                    m_gate=old.gates.M, p_gate=old.gates.P, l_gate=old.gates.L,
                    ml_status=old.ml_status, ml_score=old.ml_score, fusion_output=self._fusion.get(target.target_id),
                    active_actions=old.actions, all_removed=old.removed_actions,
                    off_ml_medium=target.rb_level == "MEDIUM" and not self.config.ml_enabled,
                )
            elif unchanged and old and old.ml_status == "INVALID_INPUT":
                tr = old.model_copy(update=dict(processing_status="INCONCLUSIVE", session_closed=True,
                    processing_reason="MISSING_M_INPUT", pending_question_field=None,
                    pending_question_prompt=None, pending_question_id=None))
            else:
                tr = self._route_target(target, assessment_id=assessment_id, snap_hash=snap_hash)
            if (tr is not old and tr.processing_status in ("INCONCLUSIVE", "UNAVAILABLE")
                    and (self.trace[-1].target_id != tr.target_id or self.trace[-1].step_code not in ("07b", "07c"))):
                self._append_trace(
                    assessment_id=assessment_id, target_id=tr.target_id, snapshot_hash=snap_hash,
                    step_code="07b" if tr.processing_status == "UNAVAILABLE" else "07c",
                    event_type=tr.processing_status, reason=tr.processing_reason,
                    versions=ComponentVersions(policy_version=self.config.config_version),
                )
            # Reference context is bound to an exact input snapshot, never carried stale
            # from an unchanged sibling target after another target supplies new data.
            if tr.reference_context and tr.reference_context.snapshot_hash != snap_hash:
                tr = tr.model_copy(update={"reference_context": None})
            target_results.append(tr)
        if not defer_display:
            self._display_next(target_results, assessment_id, snap_hash)
        target_results = [
            t if t is prior.get(t.target_id) else _render_explanation(t, self.explanation_port)
            for t in target_results
        ]

        case_status, case_reason, any_closed = _aggregate_case_status(target_results)
        if any_closed and all(t.processing_status in ("COMPLETED", "INCONCLUSIVE", "OUT_OF_SCOPE") for t in target_results):
            self.session_closed = True

        result = CaseRoutingResult(
            case_id=self.case_id,
            assessment_id=assessment_id,
            revision=self.revision,
            fact_version=self.fact_version,
            snapshot_hash=snap_hash,
            config_version=self.config.config_version,
            processing_status=case_status,
            processing_reason=case_reason,
            session_closed=self.session_closed,
            case_score=evaluation.case_score,
            case_level=evaluation.case_level,
            turns_used=self.turns_used,
            targets=tuple(target_results),
            trace=tuple(self.trace),
        )
        self.last_result = result
        return result

    def _route_target(self, target: CoreTargetEvaluation, *, assessment_id: str, snap_hash: str) -> TargetResult:
        versions = ComponentVersions(policy_version=self.config.config_version)
        ev_ids = tuple(e.evidence_id for e in target.evidence)
        prev_actions = self.prev_actions_by_target.get(target.target_id, ())
        p_gate, active_actions, removed_now = _p_gate_and_actions(target, prev_actions)
        self.prev_actions_by_target[target.target_id] = active_actions
        if removed_now:
            self.removed_actions_by_target.setdefault(target.target_id, []).extend(removed_now)
        all_removed = tuple(self.removed_actions_by_target.get(target.target_id, ()))

        self._append_trace(
            assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
            step_code="02", event_type="RB_AND_P", reason=f"RB_{target.rb_level}_{target.score}",
            versions=versions, evidence_ids=ev_ids,
        )

        # LOW path
        if target.rb_level == "LOW":
            l_pass = (
                target.is_complete
                and target.has_positive_exclusion_basis
                and target.has_explicit_target
                and not target.has_unresolved_withdrawal_request
                and not target.missing_facts
                and p_gate.status != "PASS"
            )
            if l_pass and self.config.low_early_exit_authorized:
                l_gate = GateResult(gate="L", status="PASS", reason="LOW_COMPLETE_NO_UNRESOLVED_SIGNALS", evidence_ids=ev_ids)
                m_gate = GateResult(gate="M", status="SKIPPED_BY_POLICY", reason="LOW_EARLY_EXIT")
                d_gate = GateResult(gate="D", status="SKIPPED_BY_POLICY", reason="LOW_EARLY_EXIT")
                self._append_trace(
                    assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                    step_code="10", event_type="LOW_EARLY_EXIT", reason="L_PASSED", versions=versions,
                )
                return TargetResult(
                    target_id=target.target_id, processing_status="COMPLETED", processing_reason="LOW_EARLY_EXIT",
                    session_closed=True, risk_level="LOW", risk_maturity="FINAL",
                    rb_score=target.score, rb_level="LOW", ml_status="NOT_RUN",
                    matched_rules=target.matched_rules, matched_combinations=target.matched_combinations,
                    gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                    actions=active_actions, removed_actions=all_removed,
                )
            # L failed -> LOW cannot use MEDIUM's off-ML shortcut (G02b)
            l_gate = GateResult(gate="L", status="FAIL", reason="UNRESOLVED_SIGNAL_OR_INCOMPLETE", evidence_ids=ev_ids)
            if not self.config.ml_config_present or not self.config.ml_enabled:
                m_gate = GateResult(gate="M", status="UNKNOWN", reason="ML_REQUIRED_FOR_UNRESOLVED_LOW")
                d_gate = GateResult(gate="D", status="FAIL", reason="ML_UNAVAILABLE_FOR_LOW")
                self._append_trace(
                    assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                    step_code="07b", event_type="UNAVAILABLE", reason="LOW_CANNOT_SKIP_ML",
                    versions=versions, error_code="ML_UNAVAILABLE",
                )
                return TargetResult(
                    target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="ML_UNAVAILABLE",
                    risk_level="LOW", risk_maturity="PROVISIONAL", rb_score=target.score, rb_level="LOW",
                    ml_status="NOT_RUN", matched_rules=target.matched_rules,
                    matched_combinations=target.matched_combinations, missing_facts=target.missing_facts,
                    gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                    actions=active_actions, removed_actions=all_removed,
                )
            return self._run_ml_fusion_agent(
                target, assessment_id=assessment_id, snap_hash=snap_hash,
                p_gate=p_gate, l_gate=l_gate, active_actions=active_actions, all_removed=all_removed,
            )

        # MEDIUM path
        if target.rb_level == "MEDIUM":
            l_gate = GateResult(gate="L", status="SKIPPED_BY_POLICY", reason="MEDIUM_ROUTE")
            if not self.config.ml_config_present:
                m_gate = GateResult(gate="M", status="UNKNOWN", reason="MISSING_CONFIG")
                d_gate = GateResult(gate="D", status="FAIL", reason="MISSING_CONFIG")
                self._append_trace(
                    assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                    step_code="07b", event_type="UNAVAILABLE", reason="MISSING_CONFIG",
                    versions=versions, error_code="MISSING_CONFIG",
                )
                return TargetResult(
                    target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="MISSING_CONFIG",
                    risk_level="MEDIUM", risk_maturity="PROVISIONAL", rb_score=target.score, rb_level="MEDIUM",
                    ml_status="NOT_RUN", matched_rules=target.matched_rules,
                    matched_combinations=target.matched_combinations, missing_facts=target.missing_facts,
                    gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                    actions=active_actions, removed_actions=all_removed,
                )
            if not self.config.ml_enabled:
                # Approved rev 2 path: 03 -> 05 (0 ML calls, 0 Fusion calls)
                m_gate = GateResult(gate="M", status="SKIPPED_BY_POLICY", reason="DISABLED_BY_CONFIG")
                self._append_trace(
                    assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                    step_code="03", event_type="NOT_RUN", reason="DISABLED_BY_CONFIG", versions=versions,
                )
                return self._run_agent_and_finalize(
                    target, assessment_id=assessment_id, snap_hash=snap_hash,
                    m_gate=m_gate, p_gate=p_gate, l_gate=l_gate,
                    ml_status="NOT_RUN", ml_score=None, fusion_output=None,
                    active_actions=active_actions, all_removed=all_removed,
                    off_ml_medium=True,
                )
            return self._run_ml_fusion_agent(
                target, assessment_id=assessment_id, snap_hash=snap_hash,
                p_gate=p_gate, l_gate=l_gate, active_actions=active_actions, all_removed=all_removed,
            )

        # HIGH path (including C01/C02): skips ML, always goes to Agent
        m_gate = GateResult(gate="M", status="SKIPPED_BY_POLICY", reason="HIGH_ROUTE")
        l_gate = GateResult(gate="L", status="SKIPPED_BY_POLICY", reason="HIGH_ROUTE")
        return self._run_agent_and_finalize(
            target, assessment_id=assessment_id, snap_hash=snap_hash,
            m_gate=m_gate, p_gate=p_gate, l_gate=l_gate,
            ml_status="NOT_RUN", ml_score=None, fusion_output=None,
            active_actions=active_actions, all_removed=all_removed,
            off_ml_medium=False,
        )

    def _run_ml_fusion_agent(
        self,
        target: CoreTargetEvaluation,
        *,
        assessment_id: str,
        snap_hash: str,
        p_gate: GateResult,
        l_gate: GateResult,
        active_actions: tuple[ActionRecommendation, ...],
        all_removed: tuple[ActionRecommendation, ...],
    ) -> TargetResult:
        versions = ComponentVersions(policy_version=self.config.config_version)
        if self.ml_port is None:
            m_gate = GateResult(gate="M", status="UNKNOWN", reason="ML_PORT_MISSING")
            d_gate = GateResult(gate="D", status="FAIL", reason="ML_UNAVAILABLE")
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="ML_UNAVAILABLE",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status="UNAVAILABLE", matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        try:
            ml_check = self.ml_port.check_input(target, snap_hash)
            _validate_port(ml_check, MlInputCheck, self.config)
        except Exception:
            m_gate = GateResult(gate="M", status="UNKNOWN", reason="ML_INPUT_CHECK_ERROR")
            d_gate = GateResult(gate="D", status="FAIL", reason="ML_INPUT_CHECK_ERROR")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="UNAVAILABLE", reason="ML_INPUT_CHECK_ERROR",
                versions=versions, error_code="ML_INPUT_CHECK_ERROR",
            )
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="ML_INPUT_CHECK_ERROR",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status="UNAVAILABLE", matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )
        if ml_check.internal_error or (not ml_check.input_valid and not ml_check.missing_user_field):
            m_gate = GateResult(gate="M", status="FAIL", reason=ml_check.reason)
            d_gate = GateResult(gate="D", status="FAIL", reason="INTERNAL_FEATURE_ERROR")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="UNAVAILABLE", reason=ml_check.reason,
                versions=versions, error_code="FEATURE_ERROR",
            )
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="FEATURE_ERROR",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status="INVALID_INPUT", matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        if not ml_check.input_valid:
            m_gate = GateResult(gate="M", status="FAIL", reason=ml_check.reason)
            d_gate = GateResult(gate="D", status="UNKNOWN", reason="NEEDS_M_INPUT")
            field_name = ml_check.missing_user_field.strip()
            return self._ask_question_or_stop(
                target, assessment_id=assessment_id, snap_hash=snap_hash,
                m_gate=m_gate, p_gate=p_gate, l_gate=l_gate, d_gate=d_gate,
                field_name=field_name, prompt=f"Vui lòng bổ sung thông tin: {field_name}.",
                ml_status="INVALID_INPUT", active_actions=active_actions, all_removed=all_removed,
                step_code="04",
            )

        m_gate = GateResult(gate="M", status="PASS", reason="INPUT_VALID")
        try:
            ml_out = self.ml_port.predict(target, snap_hash)
            _validate_port(ml_out, MlOutput, self.config)
        except Exception:
            d_gate = GateResult(gate="D", status="FAIL", reason="ML_EXCEPTION")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="UNAVAILABLE", reason="ML_EXCEPTION",
                versions=versions, ml_calls=1, error_code="ML_EXCEPTION",
            )
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="ML_EXCEPTION",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status="UNAVAILABLE", ml_score=None, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )
        versions = versions.model_copy(update={"ml_version": ml_out.model_version, "calibration_version": ml_out.calibration_version})
        self._append_trace(
            assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
            step_code="04", event_type="ML", reason=ml_out.status, versions=versions, ml_calls=1,
            error_code=ml_out.error_code,
        )
        valid_score = (
            ml_out.status == "VALID"
            and ml_out.score is not None
            and not isinstance(ml_out.score, bool)
            and isinstance(ml_out.score, (int, float))
            and 0.0 <= ml_out.score <= 1.0
        )
        if not valid_score:
            d_gate = GateResult(gate="D", status="FAIL", reason=f"ML_{ml_out.status}_OR_RANGE")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="UNAVAILABLE", reason="ML_INVALID_OR_OUT_OF_RANGE",
                versions=versions, error_code=ml_out.error_code or "ML_ERROR",
            )
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason=ml_out.error_code or "ML_ERROR",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status="UNAVAILABLE", ml_score=None, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        if not self.config.fusion_config_present or self.fusion_port is None:
            d_gate = GateResult(gate="D", status="FAIL", reason="FUSION_NOT_CONFIGURED")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="UNAVAILABLE", reason="FUSION_NOT_CONFIGURED",
                versions=versions, error_code="FUSION_NOT_CONFIGURED",
            )
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="FUSION_NOT_CONFIGURED",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status="VALID", ml_score=float(ml_out.score), matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        try:
            fusion_out = self.fusion_port.fuse(target, ml_out, snap_hash)
            _validate_port(fusion_out, FusionOutput, self.config)
        except Exception:
            d_gate = GateResult(gate="D", status="FAIL", reason="FUSION_EXCEPTION")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="UNAVAILABLE", reason="FUSION_EXCEPTION",
                versions=versions, fusion_calls=1, error_code="FUSION_EXCEPTION",
            )
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="FUSION_EXCEPTION",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status="VALID", ml_score=float(ml_out.score), matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )
        versions = versions.model_copy(update={"fusion_version": fusion_out.fusion_version})
        self._append_trace(
            assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
            step_code="04", event_type="FUSION", reason=fusion_out.status, versions=versions, fusion_calls=1,
            error_code=fusion_out.error_code,
        )
        if fusion_out.status == "ABSTAINED":
            self._fusion[target.target_id] = fusion_out
            return self._run_agent_and_finalize(
                target, assessment_id=assessment_id, snap_hash=snap_hash,
                m_gate=m_gate, p_gate=p_gate, l_gate=l_gate,
                ml_status="VALID", ml_score=float(ml_out.score), fusion_output=fusion_out,
                active_actions=active_actions, all_removed=all_removed, off_ml_medium=False,
            )
        if fusion_out.status != "VALID" or fusion_out.proposed_level not in ("LOW", "MEDIUM", "HIGH"):
            d_gate = GateResult(gate="D", status="FAIL", reason="FUSION_ERROR")
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="FUSION_ERROR",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status="VALID", ml_score=float(ml_out.score), matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        self._fusion[target.target_id] = fusion_out
        return self._run_agent_and_finalize(
            target, assessment_id=assessment_id, snap_hash=snap_hash,
            m_gate=m_gate, p_gate=p_gate, l_gate=l_gate,
            ml_status="VALID", ml_score=float(ml_out.score), fusion_output=fusion_out,
            active_actions=active_actions, all_removed=all_removed,
            off_ml_medium=False,
        )

    def _review_after_kn_failure(self):
        """Legacy profiles stop when their required verification port fails."""
        return False

    def _run_agent_and_finalize(
        self,
        target: CoreTargetEvaluation,
        *,
        assessment_id: str,
        snap_hash: str,
        m_gate: GateResult,
        p_gate: GateResult,
        l_gate: GateResult,
        ml_status: MlStatus,
        ml_score: float | None,
        fusion_output: FusionOutput | None,
        active_actions: tuple[ActionRecommendation, ...],
        all_removed: tuple[ActionRecommendation, ...],
        off_ml_medium: bool,
    ) -> TargetResult:
        versions = ComponentVersions(
            policy_version=self.config.config_version,
            fusion_version=fusion_output.fusion_version if fusion_output else None,
        )
        disagreement = bool(
            fusion_output is not None
            and fusion_output.proposed_level is not None
            and fusion_output.proposed_level != target.rb_level
        )
        kn_out: KnOutput | None = None
        kn_calls = 0
        kn_required = self.config.kn_required or ("C09" in target.matched_combinations)
        if kn_required:
            if self.kn_port is None:
                kn_out = KnOutput(status="ERROR", error_code="KN_PORT_MISSING")
            else:
                kn_calls = 1
                try:
                    kn_out = self.kn_port.verify(target, snap_hash)
                    _validate_port(kn_out, KnOutput, self.config)
                except Exception:
                    kn_out = KnOutput(status="ERROR", error_code="KN_EXCEPTION")
            versions = versions.model_copy(update={"kn_version": kn_out.version})
            if kn_out.status == "ERROR":
                d_gate = GateResult(gate="D", status="FAIL", reason=kn_out.error_code or "KN_ERROR")
                self._append_trace(
                    assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                    step_code="07b", event_type="UNAVAILABLE", reason="KN_ERROR",
                    versions=versions, kn_calls=kn_calls, error_code=kn_out.error_code or "KN_ERROR",
                )
                if not self._review_after_kn_failure():
                    return TargetResult(
                        target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="KN_ERROR",
                        risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                        ml_status=ml_status, ml_score=ml_score,
                        fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                        disagreement=disagreement, matched_rules=target.matched_rules,
                        matched_combinations=target.matched_combinations,
                        gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                        actions=active_actions, removed_actions=all_removed,
                    )
                # Verification failure cannot replace context review. Keep the
                # failure/provisional state, but still ask an answerable context gap.
                kn_calls = 0


        if self.agent_port is None:
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="UNAVAILABLE", reason="AGENT_UNAVAILABLE",
                versions=versions, kn_calls=kn_calls, error_code="AGENT_UNAVAILABLE",
            )
            d_gate = GateResult(gate="D", status="FAIL", reason="AGENT_UNAVAILABLE")
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="AGENT_UNAVAILABLE",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        asked_for_target = frozenset(f for (t, f) in self.asked_keys if t == target.target_id)
        try:
            agent_out = self.agent_port.review(
                target,
                provisional_level=target.rb_level,
                fusion_output=fusion_output,
                kn_output=kn_out,
                asked_fields=asked_for_target,
                turns_remaining=max(0, self.max_turns - self.turns_used),
                snapshot_hash=snap_hash,
            )
            _validate_port(agent_out, AgentOutput, self.config)
            if type(agent_out.reference_calls) is not int or agent_out.reference_calls not in (0,1):
                raise ValueError("Invalid reference call count")
            if agent_out.reference_context is not None:
                ref=CoreReferenceContext.model_validate(agent_out.reference_context.model_dump(mode="json"))
                if ref.target_id!=target.target_id or ref.snapshot_hash!=snap_hash:
                    raise ValueError("Foreign reference context")
        except Exception:
            d_gate = GateResult(gate="D", status="FAIL", reason="AGENT_EXCEPTION")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="UNAVAILABLE", reason="AGENT_EXCEPTION",
                versions=versions, agent_calls=1, kn_calls=kn_calls, error_code="AGENT_EXCEPTION",
            )
            return TargetResult(
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="AGENT_EXCEPTION",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )
        versions = versions.model_copy(update={"agent_version": agent_out.agent_version})
        self._append_trace(
            assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
            step_code="05", event_type="AGENT", reason=agent_out.status,
            versions=versions, agent_calls=1, kn_calls=kn_calls, error_code=agent_out.error_code,
        )

        if agent_out.reference_context is not None:
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="05", event_type="REFERENCE_LOOKUP", reason=agent_out.reference_context.status,
                versions=versions.model_copy(update={"kn_version":agent_out.reference_context.release}),
                kn_calls=agent_out.reference_calls,
            )

        for reason in agent_out.context_reasons:
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="05", event_type="CONTEXT_REVIEW", reason=reason,
                versions=versions, evidence_ids=agent_out.evidence_ids,
            )

        # G22: Agent must never write risk labels, scores, or unknown statuses
        if (
            agent_out.status not in ("SUFFICIENT", "NEEDS_INPUT", "CONFLICT", "ERROR")
            or agent_out.proposed_label is not None
            or agent_out.proposed_score is not None
        ):
            d_gate = GateResult(gate="D", status="FAIL", reason="AGENT_CONTRACT_VIOLATION")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="CONTRACT_VIOLATION", reason="AGENT_CANNOT_SET_LABEL_OR_SCORE",
                versions=versions, error_code="AGENT_CONTRACT_VIOLATION",
            )
            return TargetResult(
                reference_context=agent_out.reference_context,
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="AGENT_CONTRACT_VIOLATION",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        if agent_out.status == "ERROR":
            d_gate = GateResult(gate="D", status="FAIL", reason=agent_out.error_code or "AGENT_ERROR")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07b", event_type="UNAVAILABLE", reason="AGENT_ERROR",
                versions=versions, error_code=agent_out.error_code or "AGENT_ERROR",
            )
            return TargetResult(
                reference_context=agent_out.reference_context,
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason=agent_out.error_code or "AGENT_ERROR",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL", rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        # G11: Demo-only KN source cannot finalize
        if kn_out is not None and kn_out.status == "DEMO_ONLY":
            d_gate = GateResult(gate="D", status="FAIL", reason="DEMO_SOURCE_ONLY")
            return TargetResult(
                reference_context=agent_out.reference_context,
                target_id=target.target_id, processing_status="INCONCLUSIVE", processing_reason="DEMO_SOURCE_ONLY",
                session_closed=True, risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        # Downgrade guard: never downgrade based solely on SELF_DECLARED / USER_REPORTED
        if agent_out.downgrade_requested and not (
            kn_out and kn_out.status == "VALID" and kn_out.supports_downgrade
            and kn_out.source_id in agent_out.evidence_ids
            and agent_out.downgrade_evidence_provenance not in ("SELF_DECLARED", "USER_REPORTED")
        ):
            d_gate = GateResult(gate="D", status="FAIL", reason="SELF_DECLARED_CANNOT_DOWNGRADE")
            return TargetResult(
                reference_context=agent_out.reference_context,
                target_id=target.target_id, processing_status="INCONCLUSIVE", processing_reason="SELF_DECLARED_CANNOT_DOWNGRADE",
                session_closed=True, risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations, conflicts=agent_out.conflicts,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        if agent_out.status == "NEEDS_INPUT":
            if not agent_out.proposed_question_field or not agent_out.proposed_question_field.strip():
                d_gate = GateResult(gate="D", status="FAIL", reason="INVALID_AGENT_QUESTION_SPEC")
                self._append_trace(
                    assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                    step_code="07b", event_type="UNAVAILABLE", reason="NEEDS_INPUT_MISSING_FIELD",
                    versions=versions, error_code="INVALID_AGENT_QUESTION_SPEC",
                )
                return TargetResult(
                reference_context=agent_out.reference_context,
                    target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="INVALID_AGENT_QUESTION_SPEC",
                    risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                    rb_score=target.score, rb_level=target.rb_level,
                    ml_status=ml_status, ml_score=ml_score,
                    fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                    disagreement=disagreement, matched_rules=target.matched_rules,
                    matched_combinations=target.matched_combinations, missing_facts=agent_out.missing_facts,
                    gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                    actions=active_actions, removed_actions=all_removed,
                )
            d_gate = GateResult(gate="D", status="FAIL", reason="MISSING_DECIDING_FACT")
            return self._ask_question_or_stop(
                target, assessment_id=assessment_id, snap_hash=snap_hash,
                m_gate=m_gate, p_gate=p_gate, l_gate=l_gate, d_gate=d_gate,
                field_name=agent_out.proposed_question_field.strip(),
                prompt=agent_out.proposed_question_prompt or f"Cần làm rõ: {agent_out.proposed_question_field}",
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, active_actions=active_actions, all_removed=all_removed,
                step_code="06", conflicts=agent_out.conflicts, reference_context=agent_out.reference_context,
            )

        if kn_out is not None and kn_out.status == "ERROR":
            return TargetResult(
                reference_context=agent_out.reference_context,
                target_id=target.target_id, processing_status="UNAVAILABLE", processing_reason="KN_ERROR",
                risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                missing_facts=tuple(dict.fromkeys((*target.missing_facts,*agent_out.missing_facts))),
                gates=GatesSnapshot(M=m_gate,P=p_gate,L=l_gate,
                    D=GateResult(gate="D",status="FAIL",reason=kn_out.error_code or "KN_ERROR")),
                actions=active_actions, removed_actions=all_removed,
            )

        if agent_out.status == "CONFLICT" or agent_out.conflicts:
            d_gate = GateResult(gate="D", status="FAIL", reason="UNRESOLVED_CONFLICT")
            return TargetResult(
                reference_context=agent_out.reference_context,
                target_id=target.target_id, processing_status="INCONCLUSIVE", processing_reason="UNRESOLVED_CONFLICT",
                session_closed=True, risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations, conflicts=agent_out.conflicts,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        if (agent_out.missing_facts or target.missing_facts or not target.is_complete
                or (target.rb_level == "LOW" and not target.has_positive_exclusion_basis)):
            d_gate = GateResult(gate="D", status="FAIL", reason="MISSING_DECIDING_FACT")
            return TargetResult(
                reference_context=agent_out.reference_context,
                target_id=target.target_id, processing_status="INCONCLUSIVE", processing_reason="MISSING_DECIDING_FACT",
                session_closed=True, risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=disagreement, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                missing_facts=tuple(dict.fromkeys((*target.missing_facts, *agent_out.missing_facts))),
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        # Policy checks before finalizing
        if off_ml_medium and not self.config.medium_off_ml_finalize_authorized:
            d_gate = GateResult(gate="D", status="FAIL", reason="POLICY_PENDING")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07c", event_type="POLICY_PENDING", reason="MEDIUM_OFF_ML_LACKS_FINAL_AUTHORITY",
                versions=versions,
            )
            return TargetResult(
                reference_context=agent_out.reference_context,
                target_id=target.target_id, processing_status="INCONCLUSIVE", processing_reason="POLICY_PENDING",
                session_closed=True, risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                rb_score=target.score, rb_level=target.rb_level,
                ml_status="NOT_RUN", ml_score=None, fusion_proposed_level=None, disagreement=False,
                matched_rules=target.matched_rules, matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        if fusion_output and fusion_output.status == "ABSTAINED":
            return TargetResult(
                reference_context=agent_out.reference_context, target_id=target.target_id,
                processing_status="INCONCLUSIVE", processing_reason="MODEL_UNCERTAINTY",
                session_closed=True, risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                rb_score=target.score, rb_level=target.rb_level, ml_status=ml_status, ml_score=ml_score,
                matched_rules=target.matched_rules, matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate,P=p_gate,L=l_gate,D=GateResult(gate="D",status="UNKNOWN",reason="MODEL_UNCERTAINTY")),
                actions=active_actions, removed_actions=all_removed,
            )
        if disagreement and not self.config.disagreement_policy_approved:
            d_gate = GateResult(gate="D", status="FAIL", reason="POLICY_PENDING")
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07c", event_type="POLICY_PENDING", reason="DISAGREEMENT_POLICY_PENDING",
                versions=versions,
            )
            return TargetResult(
                reference_context=agent_out.reference_context,
                target_id=target.target_id, processing_status="INCONCLUSIVE", processing_reason="POLICY_PENDING",
                session_closed=True, risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                rb_score=target.score, rb_level=target.rb_level,
                ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
                disagreement=True, matched_rules=target.matched_rules,
                matched_combinations=target.matched_combinations,
                gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )

        d_gate = GateResult(gate="D", status="PASS", reason="AGENT_VERIFIED_SUFFICIENT")
        self._append_trace(
            assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
            step_code="10", event_type="COMPLETED", reason="D_PASSED", versions=versions,
        )
        return TargetResult(
                reference_context=agent_out.reference_context,
            target_id=target.target_id, processing_status="COMPLETED", processing_reason="D_PASSED",
            session_closed=True, risk_level=target.rb_level, risk_maturity="FINAL",
            rb_score=target.score, rb_level=target.rb_level,
            ml_status=ml_status, ml_score=ml_score,
            fusion_proposed_level=fusion_output.proposed_level if fusion_output else None,
            disagreement=disagreement, matched_rules=target.matched_rules,
            matched_combinations=target.matched_combinations,
            gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
            actions=active_actions, removed_actions=all_removed,
        )

    def _ask_question_or_stop(
        self,
        target: CoreTargetEvaluation,
        *,
        assessment_id: str,
        snap_hash: str,
        m_gate: GateResult,
        p_gate: GateResult,
        l_gate: GateResult,
        d_gate: GateResult,
        field_name: str,
        prompt: str,
        ml_status: MlStatus,
        active_actions: tuple[ActionRecommendation, ...],
        all_removed: tuple[ActionRecommendation, ...],
        step_code: str,
        conflicts: tuple[str, ...] = (),
        reference_context: CoreReferenceContext | None = None,
        ml_score: float | None = None,
        fusion_proposed_level: RiskLevel | None = None,
        disagreement: bool = False,
    ) -> TargetResult:
        versions = ComponentVersions(policy_version=self.config.config_version)
        key = (target.target_id, field_name)
        if key in self.asked_keys or self.turns_used >= self.max_turns:
            self._append_trace(
                assessment_id=assessment_id, target_id=target.target_id, snapshot_hash=snap_hash,
                step_code="07c", event_type="STOP_NO_TURNS", reason="BUDGET_EXHAUSTED_OR_ALREADY_ASKED",
                versions=versions,
            )
            return TargetResult(
            reference_context=reference_context,
                target_id=target.target_id, processing_status="INCONCLUSIVE",
                processing_reason="BUDGET_EXHAUSTED_OR_ALREADY_ASKED",
                session_closed=True, risk_level=target.rb_level, risk_maturity="PROVISIONAL",
                rb_score=target.score, rb_level=target.rb_level, ml_status=ml_status, ml_score=ml_score,
                fusion_proposed_level=fusion_proposed_level, disagreement=disagreement,
                matched_rules=target.matched_rules, matched_combinations=target.matched_combinations,
                missing_facts=(field_name,), conflicts=conflicts, gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
                actions=active_actions, removed_actions=all_removed,
            )
        self._questions[target.target_id] = (field_name, prompt, step_code)
        return TargetResult(
            reference_context=reference_context,
            target_id=target.target_id, processing_status="RUNNING", processing_reason="QUEUED",
            risk_level=target.rb_level, risk_maturity="PROVISIONAL",
            rb_score=target.score, rb_level=target.rb_level, ml_status=ml_status, ml_score=ml_score,
            fusion_proposed_level=fusion_proposed_level, disagreement=disagreement,
            matched_rules=target.matched_rules, matched_combinations=target.matched_combinations,
            missing_facts=(field_name,), conflicts=conflicts, gates=GatesSnapshot(M=m_gate, P=p_gate, L=l_gate, D=d_gate),
            actions=active_actions, removed_actions=all_removed,
        )

    def _display_next(self, results, assessment_id, snap_hash):
        positions = {t.target_id: i for i, t in enumerate(results)}
        for tid in list(self._questions):
            field_name, prompt, step = self._questions.pop(tid)
            idx = positions[tid]
            if self.turns_used >= self.max_turns:
                results[idx] = results[idx].model_copy(update=dict(
                    processing_status="INCONCLUSIVE", processing_reason="BUDGET_EXHAUSTED", session_closed=True,
                ))
                self._append_trace(
                    assessment_id=assessment_id, target_id=tid, snapshot_hash=snap_hash,
                    step_code="07c", event_type="STOP_NO_TURNS", reason="BUDGET_EXHAUSTED",
                    versions=ComponentVersions(policy_version=self.config.config_version),
                )
                continue
            self.turns_used += 1
            self.asked_keys.add((tid, field_name))
            qid = f"q-{self.turns_used}-{_digest(self._session_id, tid, field_name, snap_hash)}"
            self.pending_question = (tid, field_name, qid)
            self._append_trace(
                assessment_id=assessment_id, target_id=tid, snapshot_hash=snap_hash,
                step_code=step, event_type="DISPLAY", reason=f"ASK:{field_name}",
                versions=ComponentVersions(policy_version=self.config.config_version), question_id=qid,
            )
            results[idx] = results[idx].model_copy(update=dict(
                processing_status="NEEDS_INPUT", processing_reason=f"ASK:{field_name}",
                pending_question_id=qid, pending_question_field=field_name, pending_question_prompt=prompt,
            ))
            break

    @_serialized
    def confirm_display_retry(self, *, owner_id: str, question_id: str) -> CaseRoutingResult:
        if owner_id != self.owner_id:
            return self._record_rejection(owner_id=owner_id, step_code="ACCESS_DENIED", event_type="ACCESS_DENIED", reason="OWNER_MISMATCH")
        self._require_assessment()
        if self.pending_question and self.pending_question[2] == question_id:
            self._append_trace(
                assessment_id=self.last_result.assessment_id if self.last_result else "asm-0",
                target_id=self.pending_question[0],
                snapshot_hash=self.last_result.snapshot_hash if self.last_result else "none",
                step_code="DISPLAY_REPLAY", event_type="DISPLAY_REPLAY", reason="IDEMPOTENT_DISPLAY_RETRY",
                versions=ComponentVersions(policy_version=self.config.config_version),
                question_id=question_id,
            )
        assert self.last_result is not None
        return self.last_result.model_copy(update={"trace": tuple(self.trace)})

    @_serialized
    def submit_answer(
        self,
        *,
        owner_id: str,
        submission_id: str,
        expected_revision: int,
        question_id: str,
        answer_value: str,
    ) -> CaseRoutingResult:
        if owner_id != self.owner_id:
            return self._record_rejection(owner_id=owner_id, step_code="ACCESS_DENIED", event_type="ACCESS_DENIED", reason="OWNER_MISMATCH")
        self._require_assessment()
        if not all(map(_text, (question_id, answer_value, submission_id))):
            return self._record_rejection(owner_id=owner_id, step_code="INVALID_ANSWER",
                                          event_type="INVALID_ANSWER", reason="EMPTY_ANSWER_OR_KEY")
        payload_hash = _digest(question_id, answer_value)
        idem_key = (self.case_id, submission_id)
        if idem_key in self.idempotency_store:
            prev_hash, prev_receipt = self.idempotency_store[idem_key]
            if prev_hash != payload_hash:
                return self._record_rejection(owner_id=owner_id, step_code="KEY_CONFLICT", event_type="KEY_CONFLICT", reason="SUBMISSION_ID_REUSED_WITH_DIFFERENT_CONTENT")
            self._append_trace(
                assessment_id=prev_receipt.assessment_id, target_id="CASE",
                snapshot_hash=prev_receipt.snapshot_hash,
                step_code="REPLAY", event_type="REPLAY", reason="IDEMPOTENT_REPLAY",
                versions=ComponentVersions(policy_version=self.config.config_version),
                question_id=question_id,
            )
            return prev_receipt.model_copy(update={"trace": tuple(self.trace)})
        if self.session_closed:
            return self._record_rejection(owner_id=owner_id, step_code="CLOSED", event_type="CLOSED", reason="SESSION_CLOSED")
        if type(expected_revision) is not int or expected_revision != self.revision:
            return self._record_rejection(owner_id=owner_id, step_code="REVISION_CONFLICT", event_type="REVISION_CONFLICT", reason=f"EXPECTED_{expected_revision}_GOT_{self.revision}")
        if self.pending_question is None or question_id != self.pending_question[2]:
            return self._record_rejection(owner_id=owner_id, step_code="QUESTION_MISMATCH", event_type="QUESTION_MISMATCH", reason="WRONG_OR_STALE_QUESTION_ID")

        pq_target, pq_field, _ = self.pending_question
        assert self.last_result and self.last_case_input and self._evaluation
        evaluation = self._evaluation
        snap_hash = self.last_result.snapshot_hash
        unchanged = answer_value.strip().casefold() in {"unknown", "skip", "không biết", "bỏ qua"}
        context_only = False
        if not unchanged:
            try:
                updated, mid = _with_answer(self.last_case_input, answer_value, self.fact_version + 1)
            except ValueError:
                return self._record_rejection(owner_id=owner_id, step_code="INVALID_ANSWER",
                                              event_type="INVALID_ANSWER", reason="ANSWER_OUTSIDE_CONTRACT")
            hints = {**self.message_target_hints, mid: pq_target}
            evaluation = self._evaluate_domain(updated, speaker_roles=self.last_speaker_roles,
                                            message_target_hints=hints)
            def other(result):
                return tuple(t for t in result.targets if t.target_id != pq_target)

            if other(evaluation) != other(self._evaluation):
                return self._record_rejection(owner_id=owner_id, step_code="INVALID_ANSWER",
                                              event_type="INVALID_ANSWER", reason="ANSWER_TARGET_MISMATCH")
            context_only = evaluation == self._evaluation
            self._answers.setdefault(pq_target, []).append((pq_field, answer_value))
            self.message_target_hints = hints
            self.last_case_input = updated
            self.fact_version += 1
            self.last_input_hash = self._input_digest(updated, self.last_speaker_roles, hints)
            snap_hash = _digest(self.last_input_hash, self.fact_version)
        self.revision += 1
        self.pending_question = None
        if self.agent_state is not None:
            from .agent_runtime import remember_answer
            remember_answer(self, pq_target, pq_field, answer_value,
                            None if unchanged else updated.messages[-1].source_id)
        self._append_trace(
            assessment_id=self.last_result.assessment_id, target_id=pq_target,
            snapshot_hash=snap_hash, step_code="06", event_type="ANSWER",
            reason=f"NO_NEW_FACT:{pq_field}" if unchanged else (
                f"CONTEXT_ONLY:{pq_field}" if context_only else f"ANSWER_RECORDED:{pq_field}"),
            versions=ComponentVersions(policy_version=self.config.config_version), question_id=question_id,
        )
        receipt = self._finish(evaluation, self.last_result.assessment_id, snap_hash,
                               answered=pq_target, unchanged=unchanged, context_only=context_only)
        self.idempotency_store[idem_key] = (payload_hash, receipt)
        self.last_result = receipt
        return receipt

    @_serialized
    def reject_stale_async_result(
        self,
        *,
        owner_id: str,
        kind: Literal["ML", "KN", "Q"],
        result_fact_version: int,
        result_revision: int | None = None,
    ) -> CaseRoutingResult:
        if owner_id != self.owner_id:
            return self._record_rejection(owner_id=owner_id, step_code="ACCESS_DENIED", event_type="ACCESS_DENIED", reason="OWNER_MISMATCH")
        self._require_assessment()
        # An UNKNOWN answer consumes a question but leaves fact_version unchanged.
        if kind == "Q" and (type(result_revision) is not int or result_revision != self.revision):
            return self._record_rejection(
                owner_id=owner_id, step_code="STALE_RESULT", event_type="STALE_Q",
                reason="MISSING_OR_STALE_QUESTION_REVISION",
            )
        if type(result_fact_version) is not int or result_fact_version != self.fact_version:
            return self._record_rejection(
                owner_id=owner_id, step_code="STALE_RESULT",
                event_type=f"STALE_{kind}", reason=f"STALE_FACT_VERSION_{result_fact_version}_CURRENT_{self.fact_version}",
            )
        assert self.last_result is not None
        return self.last_result


def _aggregate_case_status(targets: list[TargetResult]) -> tuple[ProcessingStatus, str, bool]:
    statuses = {t.processing_status for t in targets}
    if "NEEDS_INPUT" in statuses:
        return "NEEDS_INPUT", "TARGET_NEEDS_INPUT", False
    if "RUNNING" in statuses:
        return "RUNNING", "QUEUED", False
    if "UNAVAILABLE" in statuses:
        return "UNAVAILABLE", "TARGET_UNAVAILABLE", False
    if "INCONCLUSIVE" in statuses:
        return "INCONCLUSIVE", "TARGET_INCONCLUSIVE", True
    if statuses == {"OUT_OF_SCOPE"}:
        return "OUT_OF_SCOPE", "OUT_OF_SCOPE", True
    if statuses == {"COMPLETED"}:
        return "COMPLETED", "ALL_TARGETS_COMPLETED", True
    return "RUNNING", "IN_PROGRESS", False
