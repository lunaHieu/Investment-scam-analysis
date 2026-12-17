"""Load/compute/CAS: providers run with no database transaction held."""
from hashlib import sha256
import json

from eng01.contracts import CaseRoutingResult, CoreAnswer, CoreEvaluate, CoreReceipt
from .core_routing import CoreSession, RoutingConfig
from .core_snapshot import freeze_session, restore_session, SnapshotInvalid
from .core_session_ports import CoreConflict, CoreMissing, CoreSessionStore, CoreUnavailable


def offline_session(case_id, owner_id):
    # Missing Agent returns its existing UNAVAILABLE outcome. No fabricated provider.
    return CoreSession(case_id, owner_id, config=RoutingConfig(ml_enabled=False))


def digest(value):
    return sha256(value.encode("utf8")).hexdigest()


class CoreSessionService:
    def __init__(self, store: CoreSessionStore, factory=offline_session):
        self.store, self.factory = store, factory

    def execute(self, action, request_id, token, key=None, payload=None):
        if action not in ("READ", "EVALUATE", "ANSWER"):
            raise ValueError("Unknown CORE operation")
        if action != "READ" and (not isinstance(key, str) or not 1 <= len(key) <= 128):
            raise ValueError("Idempotency key required")
        credential = digest(token)
        key_hash = digest(key) if action != "READ" else None
        row = self.store.load(request_id, credential, key_hash)
        try:
            if action == "READ":
                if not row["snapshot"]:
                    raise CoreMissing()
                session = self._restore(row)
                if session.last_result is None:
                    raise CoreUnavailable()
                return CoreReceipt(state_version=row["state_version"], result=session.last_result)
            expected_type = CoreEvaluate if action == "EVALUATE" else CoreAnswer
            if not isinstance(payload, expected_type):
                raise ValueError("Wrong command payload")
            payload_hash = digest(json.dumps([action, payload.model_dump(mode="json")],
                                            sort_keys=True, ensure_ascii=False, separators=(",", ":")))
            # Authentication/expiry already rechecked by store, before replay.
            if row.get("replay"):
                if row["replay"]["payload_hash"] != payload_hash:
                    raise CoreConflict()
                return CoreReceipt.model_validate(row["replay"]["receipt"])
            if row["state_version"] != payload.expected_version:
                raise CoreConflict()
            if row["snapshot"]:
                session = self._restore(row)
            elif action == "EVALUATE":
                session = self.factory(payload.case_input.case_id, row["owner_id"])
            else:
                raise CoreMissing()
            if action == "EVALUATE":
                if payload.case_input.case_id != session.case_id:
                    raise CoreConflict()
                result = session.evaluate_case(payload.case_input, owner_id=session.owner_id,
                    reopen=True, reopen_authorized=True)
                if result.trace and result.trace[-1].step_code in ("CLOSED", "REOPEN_DENIED", "CASE_MISMATCH"):
                    raise CoreConflict()
            else:
                if session.session_closed or not session.pending_question or session.pending_question[2] != payload.question_id:
                    raise CoreConflict()
                result = session.submit_answer(owner_id=session.owner_id, submission_id=key_hash,
                    expected_revision=session.revision, question_id=payload.question_id, answer_value=payload.answer_value)
                if result.trace and result.trace[-1].step_code == "INVALID_ANSWER":
                    raise CoreConflict()
            if not isinstance(result, CaseRoutingResult):
                raise CoreUnavailable()
            receipt = CoreReceipt(state_version=row["state_version"] + 1, result=result)
            committed = self.store.commit(request_id, credential, key_hash, payload_hash,
                row["state_version"], freeze_session(session), receipt.model_dump(mode="json"))
            return CoreReceipt.model_validate(committed)
        except (SnapshotInvalid, KeyError, TypeError, ValueError) as exc:
            raise CoreUnavailable() from exc

    def _restore(self, row):
        snapshot = row["snapshot"]
        return restore_session(snapshot, self.factory, snapshot["state"]["case_id"], row["owner_id"])
