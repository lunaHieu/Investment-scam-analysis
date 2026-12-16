"""Coordinate authorization-scoped persistence and pure Agent policy."""
from dataclasses import asdict
from hashlib import sha256
import json
from time import perf_counter_ns
from uuid import uuid4, uuid5

from eng01.agent import Answer, Observation, Plan, Question, Scope, Snapshot, reduce_session, select_questions
from eng01.contracts import P1Assessment, VerificationReceipt


class VerifyMissing(Exception):
    """The caller has no live grant for this resource."""


class VerifyConflict(Exception):
    """The requested transition conflicts with current state."""


class VerifyUnavailable(Exception):
    """Verification data could not be accessed."""


def digest(value):
    return sha256(value.encode("ascii")).hexdigest()


def fingerprint(action, payload):
    return digest(json.dumps([action, payload.model_dump(mode="json")], sort_keys=True))


def restore_plan(data, p1):
    scope = Scope(**data["scope"])
    observations = tuple(Observation(scope, **o) for o in data["observations"])
    questions = tuple(Question(fact_id=(scope, q["concept"]),
                               **{k: v for k, v in q.items() if k != "concept"})
                      for q in data["questions"])
    return Plan(Snapshot(scope, p1), observations, questions, (), data["version"])


def pin(plan):
    observations = [{k: v for k, v in asdict(o).items() if k != "scope"} for o in plan.observations]
    questions = [{**{k: v for k, v in asdict(q).items() if k != "fact_id"}, "concept": q.fact_id[1]}
                 for q in plan.questions]
    return {"scope": asdict(plan.snapshot.scope), "observations": observations,
            "questions": questions, "excluded": plan.excluded, "version": plan.version}


class VerificationService:
    def __init__(self, store):
        self.store = store

    def execute(self, action, identifier, token, key=None, payload=None):
        started = perf_counter_ns()
        with self.store.transaction(identifier, digest(token), by_request=action == "START") as (tx, case):
            sid = case["session_id"]
            if action == "READ":
                last = tx.events(sid)[-1]
                if last["action"] == "CANCEL":
                    raise VerifyMissing()
                return VerificationReceipt(**last["receipt"])

            p1 = P1Assessment(decision_status=case["decision_status"], decision_reason=case["decision_reason"],
                              calibrated_risk_score=case["score"],
                              score_type=None if case["score"] is None else "calibrated_probability")
            key_hash, payload_hash = digest(key), fingerprint(action, payload)
            history = tx.events(sid) if sid else []
            for old in history:
                if old["key_sha256"] == key_hash:
                    if old["payload_sha256"] != payload_hash:
                        raise VerifyConflict()
                    if history[-1]["action"] == "CANCEL" and action != "CANCEL":
                        raise VerifyMissing()
                    return VerificationReceipt(**old["receipt"])
            if action == "START":
                if history:
                    if history[-1]["action"] == "CANCEL":
                        raise VerifyMissing()
                    return VerificationReceipt(**history[0]["receipt"])
                scope = Scope(case["request_id"], case["input_revision"], str(case["p1_id"]),
                              str(case["investment_id"]), str(case["event_id"]), str(case["period_id"]))
                try:
                    plan = select_questions(Snapshot(scope, p1), (
                        Observation(scope, **o) for o in case["observations"]))
                except (TypeError, ValueError) as exc:
                    raise VerifyUnavailable() from exc
                if not plan.questions:
                    raise VerifyConflict()
                sid = uuid4()
                tx.start(sid, case, pin(plan))
                status = "ACTIVE"
                state = reduce_session(plan, [])
                reply = None
            else:
                last = history[-1]["receipt"]
                if last["status"] == "CANCELLED":
                    raise VerifyMissing()
                if last["revision"] != payload.expected_revision:
                    raise VerifyConflict()
                plan = restore_plan(case["plan"], p1)
                replies = [Answer(plan.snapshot.scope, **h["reply"]) for h in history if h["reply"]]
                reply = None
                if action in ("ANSWER", "EDIT"):
                    known = any(a.code == payload.code for a in replies)
                    allowed = (last["status"] == "ACTIVE" if action == "ANSWER"
                               else last["status"] in ("ACTIVE", "COMPLETED"))
                    if not allowed or known != (action == "EDIT"):
                        raise VerifyConflict()
                    reply = {"code": payload.code, "answer": payload.answer, "source_id": str(uuid4())}
                    replies.append(Answer(plan.snapshot.scope, **reply))
                try:
                    state = reduce_session(plan, replies)
                except ValueError as exc:
                    raise VerifyConflict() from exc
                status = state.status
                if action == "STOP":
                    if last["status"] != "ACTIVE":
                        raise VerifyConflict()
                    status = "EARLY_STOPPED"
                elif action == "CANCEL":
                    status = "CANCELLED"
            receipt = VerificationReceipt(
                session_id=sid, input_revision=case["input_revision"], revision=len(history) + 1,
                status=status, context_index=None if status == "CANCELLED" else state.context_index,
                p1_score_ref=p1.calibrated_risk_score,
                questions=tuple({"code": q.code, "prompt": q.prompt} for q in plan.questions if status != "CANCELLED"),
                facts=tuple(
                    {"code": f.code, "fact_id": uuid5(sid, f.code), "answer": f.answer, "source_id": f.source_id}
                    for f in state.facts if status != "CANCELLED"
                ),
            )
            tx.append(sid, receipt, action, key_hash, payload_hash, reply, (perf_counter_ns()-started)//1000)
            return receipt
