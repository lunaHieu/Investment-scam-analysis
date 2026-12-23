"""Load/compute/CAS: providers run with no database transaction held."""
from hashlib import sha256
from datetime import datetime,timedelta,timezone
import json

from eng01.contracts import (CaseRoutingResult, CoreAnswer, CoreEvaluate, CoreReceipt, CoreFactUpdate,
                             CoreTimeline, CoreTargetDetails, CoreEvidence)
from .core_routing import CoreSession, RoutingConfig
from .core_snapshot import freeze_session, restore_session, SnapshotInvalid, verify_scenario_binding, remember_scenario_receipt
from .core_session_ports import CoreConflict, CoreMissing, CoreSessionStore, CoreUnavailable


def offline_session(case_id, owner_id):
    # Missing Agent returns its existing UNAVAILABLE outcome. No fabricated provider.
    return CoreSession(case_id, owner_id, config=RoutingConfig(ml_enabled=False))


def digest(value):
    return sha256(value.encode("utf8")).hexdigest()


def _reference_dates(result):
    today=datetime.now(timezone(timedelta(hours=7))).date()
    if result and any(t.reference_context and t.reference_context.as_of
                      and t.reference_context.as_of>today for t in result.targets):
        raise ValueError("Future reference evaluation date")
    return result


class CoreSessionService:
    def __init__(self, store: CoreSessionStore, factory=offline_session, *, compatible_factories=()):
        self.store, self.factory = store, factory
        self.compatible_factories = tuple(compatible_factories)

    def execute(self, action, request_id, token, key=None, payload=None):
        return self.execute_hashed(action,request_id,digest(token),key,payload)

    def execute_hashed(self,action,request_id,credential,key=None,payload=None):
        """Trusted worker entry; does not accept browser-supplied scores or facts."""
        if action not in ("READ", "EVALUATE", "ANSWER", "FACTS"):
            raise ValueError("Unknown CORE operation")
        if action != "READ" and (not isinstance(key, str) or not 1 <= len(key) <= 128):
            raise ValueError("Idempotency key required")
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
            expected_type = {"EVALUATE":CoreEvaluate,"ANSWER":CoreAnswer,"FACTS":CoreFactUpdate}[action]
            if not isinstance(payload, expected_type):
                raise ValueError("Wrong command payload")
            payload_hash = digest(json.dumps([action, payload.model_dump(mode="json")],
                                            sort_keys=True, ensure_ascii=False, separators=(",", ":")))
            # Authentication/expiry already rechecked by store, before replay.
            if row.get("replay"):
                if row["replay"]["payload_hash"] != payload_hash:
                    raise CoreConflict()
                receipt=CoreReceipt.model_validate(row["replay"]["receipt"])
                verify_scenario_binding(row["snapshot"],receipt.result,owner_id=row["owner_id"],
                                        receipt=receipt,key_hash=key_hash)
                _reference_dates(receipt.result)
                return receipt
            pilot_epoch=self.store.admit() if hasattr(self.store,"admit") else None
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
            elif action == "FACTS":
                from .agent_runtime import update_session_facts
                result=update_session_facts(session,payload.operations)
            else:
                if session.session_closed or not session.pending_question or session.pending_question[2] != payload.question_id:
                    raise CoreConflict()
                result = session.submit_answer(owner_id=session.owner_id, submission_id=key_hash,
                    expected_revision=session.revision, question_id=payload.question_id, answer_value=payload.answer_value)
                if result.trace and result.trace[-1].step_code == "INVALID_ANSWER":
                    raise CoreConflict()
            if not isinstance(result, CaseRoutingResult):
                raise CoreUnavailable()
            _reference_dates(result)
            receipt = CoreReceipt(state_version=row["state_version"] + 1, result=result)
            remember_scenario_receipt(session,key_hash,receipt)
            if pilot_epoch is not None:
                committed=self.store.commit_guarded(pilot_epoch,request_id,credential,key_hash,payload_hash,
                    row["state_version"],freeze_session(session),receipt.model_dump(mode="json"))
                return CoreReceipt.model_validate(committed)
            committed = self.store.commit(request_id, credential, key_hash, payload_hash,
                row["state_version"], freeze_session(session), receipt.model_dump(mode="json"))
            return CoreReceipt.model_validate(committed)
        except (SnapshotInvalid, KeyError, TypeError, ValueError) as exc:
            raise CoreUnavailable() from exc

    def explain(self,request_id,token,payload):
        from .core_postcommit_explanation import explain_committed
        try:
            return explain_committed(self,request_id,digest(token),payload)
        except (SnapshotInvalid,KeyError,TypeError,ValueError,TimeoutError) as exc:
            raise CoreUnavailable() from exc

    def facts(self, request_id, token):
        row=self.store.load(request_id,digest(token))
        if not row["snapshot"]:
            raise CoreMissing()
        session=self._restore(row)
        if session.agent_state is None:
            raise CoreConflict()
        return session.agent_state

    def timeline(self, request_id, token):
        row = self.store.load(request_id, digest(token))
        try:
            if not row["snapshot"]:
                raise CoreMissing()
            session = self._restore(row)
            if session.last_result is None or session.last_case_input is None:
                raise CoreUnavailable()
            sources = {s.source.source_id: s.source.content for s in session.last_case_input.sources}
            evaluations = {t.target_id: t for t in session._evaluation.targets} if session._evaluation else {}
            details = []
            for target in session.last_result.targets:
                evaluation = evaluations.get(target.target_id)
                evidence = []
                for reference in evaluation.evidence if evaluation else ():
                    content = sources.get(reference.source_id)
                    quote = None
                    availability = "EXTERNAL"
                    if content is None and reference.provenance in ("USER_PROVIDED", "USER_REPORTED"):
                        raise CoreUnavailable()
                    if content is not None:
                        if not 0 <= reference.start < reference.end <= len(content):
                            raise CoreUnavailable()
                        quote = content[reference.start:reference.end]
                        availability = "AVAILABLE"
                    evidence.append(CoreEvidence(reference=reference,availability=availability,matched_text=quote))
                details.append(CoreTargetDetails(target_id=target.target_id,evidence=tuple(evidence)))
            receipt = CoreReceipt(state_version=row["state_version"],result=session.last_result)
            return CoreTimeline(request_id=request_id,state_version=row["state_version"],
                                receipt=receipt,case_input=session.last_case_input,targets=tuple(details))
        except (SnapshotInvalid, KeyError, TypeError, ValueError) as exc:
            raise CoreUnavailable() from exc

    def _restore(self, row):
        snapshot = row["snapshot"]
        for factory in (self.factory, *self.compatible_factories):
            try:
                session=restore_session(snapshot, factory, snapshot["state"]["case_id"], row["owner_id"])
                _reference_dates(session.last_result)
                return session
            except SnapshotInvalid:
                continue
        raise SnapshotInvalid("No compatible pinned CORE factory")
