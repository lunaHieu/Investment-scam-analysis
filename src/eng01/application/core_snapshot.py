"""Versioned data-only CORE checkpoint. Providers/locks are always reconstructed."""
from dataclasses import asdict
from hashlib import sha256
import json

from eng01.contracts import ActionRecommendation, AgentState, ToolCallReceipt, CaseInput, CaseRoutingResult, EvidenceRef, TraceEvent
from eng01.domain import CoreCaseEvaluation, CoreTargetEvaluation
from .core_routing import CoreSession, FusionOutput
from .core_scenario_session import ScenarioSession


class SnapshotInvalid(ValueError):
    """The stored checkpoint is corrupt or incompatible with this deployment."""


_SCALARS = ("case_id", "owner_id", "revision", "fact_version", "assessment_counter",
            "turns_used", "max_turns", "session_closed", "last_input_hash", "_trace_seq", "_session_id")
_MAPS = ("last_speaker_roles", "message_target_hints", "_answers", "_questions")
_CONTEXT = ("extension_config", "transaction_json", "transaction_links", "disabled_groups", "score_mode")


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False, default=lambda x: x.model_dump(mode="json"))


def _plain(value):
    return json.loads(_json(value))


def _context(session):
    data = {"kind": type(session).__name__, "config": asdict(session.config)}
    if isinstance(session, ScenarioSession):
        data["scenario"] = {name: asdict(getattr(session, name)) if name == "extension_config"
                            else getattr(session, name) for name in _CONTEXT}
        if session.runtime_context_json is not None:
            data["scenario"]["runtime_context_json"] = session.runtime_context_json
    return _plain(data)


def _tuple(value):
    return tuple(_tuple(x) if isinstance(x, list) else x for x in value)


def freeze_session(session: CoreSession) -> dict:
    if type(session) not in (CoreSession, ScenarioSession):
        raise SnapshotInvalid("Unsupported session kind")
    state = {name: getattr(session, name) for name in (*_SCALARS, *_MAPS)}
    state.update(
        asked_keys=sorted(session.asked_keys), pending_question=session.pending_question,
        last_case_input=session.last_case_input, last_result=session.last_result, trace=session.trace,
        prev_actions_by_target=session.prev_actions_by_target,
        removed_actions_by_target=session.removed_actions_by_target,
        evaluation=asdict(session._evaluation) if session._evaluation is not None else None,
        fusion={key: asdict(value) for key, value in session._fusion.items()},
        idempotency=[[list(key), digest, result] for key, (digest, result) in sorted(session.idempotency_store.items())],
    )
    if isinstance(session,ScenarioSession) and session.runtime_context_json is not None:
        state["transport_receipt_hashes"]=dict(session._transport_receipt_hashes)
        state["transport_result_sha256"]=sha256(_json(session.last_result).encode()).hexdigest()
    schema=1
    if session.agent_state is not None:
        state["agent_state"]=session.agent_state.model_dump(mode="json")
        state["agent_receipts"]=[r.model_dump(mode="json") for r in session.agent_receipts]
    body = _plain({"schema": schema, "context": _context(session), "state": state})
    raw = _json(body)
    if len(raw.encode("utf8")) > 2_000_000:
        raise SnapshotInvalid("Checkpoint exceeds bounded session size")
    return {**body, "checksum": sha256(raw.encode("utf8")).hexdigest()}


def verify_scenario_binding(snapshot, result, *, owner_id=None, receipt=None, key_hash=None):
    """A replay/restore cannot relabel the release or the source of mock facts."""
    try:
        context = snapshot["context"]
        prototype = context.get("scenario",{}).get("runtime_context_json")
        observed = result.scenario_context
        if prototype is None:
            if observed is not None:
                raise ValueError("Unexpected scenario metadata")
            return
        expected = json.loads(prototype)
        state=snapshot["state"]
        if ((state["case_id"],state["owner_id"])!=(expected["_bound_case_id"],expected["_bound_owner_id"])
                or (owner_id is not None and owner_id!=expected["_bound_owner_id"])):
            raise ValueError("Scenario owner/case changed")
        if receipt is not None:
            actual=sha256(_json(receipt).encode()).hexdigest()
            if state["transport_receipt_hashes"].get(key_hash)!=actual:
                raise ValueError("Scenario receipt changed")
        elif sha256(_json(result).encode()).hexdigest()!=state["transport_result_sha256"]:
            raise ValueError("Scenario findings changed")
        expected={k:v for k,v in expected.items() if not k.startswith("_")}
        if observed is None:
            if result.case_score is None and result.processing_status in ("UNAVAILABLE","OUT_OF_SCOPE"):
                return
            raise ValueError("Missing scenario metadata")
        if (result.case_id != snapshot["state"]["case_id"] or
                any(getattr(observed,key) != value for key,value in expected.items())):
            raise ValueError("Scenario release/profile/mock changed")
    except (KeyError,TypeError,ValueError,AttributeError) as exc:
        raise SnapshotInvalid("Scenario metadata unavailable or incompatible") from exc


def remember_scenario_receipt(session, key_hash, receipt):
    if isinstance(session,ScenarioSession) and session.runtime_context_json is not None:
        session._transport_receipt_hashes[key_hash]=sha256(_json(receipt).encode()).hexdigest()


def restore_session(snapshot: dict, factory, case_id: str, owner_id: str) -> CoreSession:
    try:
        if set(snapshot) != {"schema", "context", "state", "checksum"} or type(snapshot["schema"]) is not int or snapshot["schema"] != 1:
            raise ValueError("Unsupported checkpoint schema")
        body = {k: snapshot[k] for k in ("schema", "context", "state")}
        if sha256(_json(body).encode("utf8")).hexdigest() != snapshot["checksum"]:
            raise ValueError("Checkpoint digest mismatch")
        session = factory(case_id, owner_id)
        if type(session) not in (CoreSession, ScenarioSession) or _context(session) != snapshot["context"]:
            raise ValueError("Checkpoint dependency/configuration changed")
        state = snapshot["state"]
        required = set(_SCALARS) | set(_MAPS) | {"asked_keys", "pending_question", "last_case_input",
            "last_result", "trace", "prev_actions_by_target", "removed_actions_by_target", "evaluation", "fusion", "idempotency"}
        if session.agent_state is not None:
            required|={"agent_state","agent_receipts"}
            session.agent_state=AgentState.model_validate(state["agent_state"])
            if (session.agent_state.owner_id,session.agent_state.case_id)!=(owner_id,case_id):
                raise ValueError("Foreign Agent state")
            session.agent_receipts=tuple(ToolCallReceipt.model_validate(r) for r in state["agent_receipts"])
        if isinstance(session,ScenarioSession) and session.runtime_context_json is not None:
            required|={"transport_receipt_hashes","transport_result_sha256"}
            hashes=state["transport_receipt_hashes"]
            if not isinstance(hashes,dict) or any(
                    not isinstance(k,str) or len(k)!=64 or not isinstance(v,str) or len(v)!=64
                    for k,v in hashes.items()):
                raise ValueError("Invalid receipt integrity")
            session._transport_receipt_hashes=dict(hashes)
        if set(state) != required or (state["case_id"], state["owner_id"]) != (case_id, owner_id):
            raise ValueError("Checkpoint identity/fields mismatch")
        for name in _SCALARS:
            setattr(session, name, state[name])
        for name in ("revision", "fact_version", "assessment_counter", "_trace_seq"):
            if type(getattr(session, name)) is not int or getattr(session, name) < 0:
                raise ValueError("Invalid counter")
        if type(session.session_closed) is not bool:
            raise ValueError("Invalid lifecycle")
        CoreSession.__post_init__(session)
        session.last_speaker_roles = state["last_speaker_roles"]
        session.message_target_hints = dict(state["message_target_hints"])
        session._answers = {k: list(_tuple(v)) for k, v in state["_answers"].items()}
        session._questions = {k: tuple(v) for k, v in state["_questions"].items()}
        session.asked_keys = {tuple(v) for v in state["asked_keys"]}
        session.pending_question = tuple(state["pending_question"]) if state["pending_question"] else None
        session.last_case_input = CaseInput.model_validate(state["last_case_input"]) if state["last_case_input"] else None
        session.last_result = CaseRoutingResult.model_validate(state["last_result"]) if state["last_result"] else None
        session.trace = [TraceEvent.model_validate(v) for v in state["trace"]]
        for name in ("prev_actions_by_target", "removed_actions_by_target"):
            values = {k: [ActionRecommendation.model_validate(a) for a in v] for k, v in state[name].items()}
            setattr(session, name, {k: tuple(v) for k, v in values.items()} if name == "prev_actions_by_target" else values)
        ev = state["evaluation"]
        if ev is not None:
            targets = []
            for item in ev["targets"]:
                item = dict(item)
                for name in ("matched_rules", "matched_combinations", "missing_facts", "obligations",
                             "destination_keys", "payment_evidence_ids", "reference_facts", "reported_answers"):
                    item[name] = _tuple(item[name])
                item["evidence"] = tuple(EvidenceRef.model_validate(e) for e in item["evidence"])
                item["input_evidence"] = tuple(EvidenceRef.model_validate(e) for e in item.get("input_evidence", ()))
                targets.append(CoreTargetEvaluation(**item))
            session._evaluation = CoreCaseEvaluation(**{**ev, "targets": tuple(targets)})
        session._fusion = {k: FusionOutput(**v) for k, v in state["fusion"].items()}
        session.idempotency_store = {tuple(key): (digest, CaseRoutingResult.model_validate(value))
                                    for key, digest, value in state["idempotency"]}
        if session._trace_seq != len(session.trace):
            raise ValueError("Checkpoint trace sequence mismatch")
        result = session.last_result
        if session.agent_state is not None:
            if any(r.request.case_id!=case_id or r.request.revision>session.revision for r in session.agent_receipts):
                raise ValueError("Foreign or future tool receipt")
        if result and (result.case_id != case_id or result.revision != session.revision
                       or result.fact_version != session.fact_version or result.turns_used != session.turns_used):
            raise ValueError("Checkpoint result/state mismatch")
        if result is not None:
            verify_scenario_binding(snapshot,result,owner_id=owner_id)
            if result.scenario_context and session.last_case_input:
                sources={s.source.source_id:s.source.content for s in session.last_case_input.sources}
                for finding in result.scenario_context.findings:
                    for e in finding.evidence:
                        if e.source_id not in sources or not 0<=e.start<e.end<=len(sources[e.source_id]):
                            raise ValueError("Foreign scenario evidence")
        return session
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise SnapshotInvalid("CORE checkpoint unavailable or incompatible") from exc
