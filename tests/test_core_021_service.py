import copy
from hashlib import sha256
import pytest

from eng01.application.core_session_service import CoreSessionService, CoreConflict, CoreMissing
from eng01.contracts.core_session import CoreEvaluate, CoreAnswer
from tests.test_core_021_snapshot import factory
from tests.test_core_020_b2_b3 import _c01_case


class Store:
    def __init__(self):
        self.row = {"owner_id": "owner", "state_version": 0, "snapshot": None}
        self.receipts = {}
    def load(self, request_id, credential, key=None):
        if credential != sha256(b"token").hexdigest():
            raise CoreMissing()
        return copy.deepcopy({**self.row, "replay": self.receipts.get(key)})
    def commit(self, request_id, credential, key, payload_hash, expected, snapshot, receipt):
        if self.row["state_version"] != expected:
            raise CoreConflict()
        self.row = {"owner_id": "owner", "state_version": expected + 1, "snapshot": copy.deepcopy(snapshot)}
        self.receipts[key] = {"payload_hash": payload_hash, "receipt": copy.deepcopy(receipt)}
        return receipt


def test_restart_answer_and_exact_replay():
    store = Store()
    body = CoreEvaluate(expected_version=0, case_input=_c01_case())
    first = CoreSessionService(store, factory()).execute("EVALUATE", "req", "token", "start", body)
    qid = first.result.targets[0].pending_question_id
    answer = CoreAnswer(expected_version=first.state_version, question_id=qid, answer_value="UNKNOWN")
    second = CoreSessionService(store, factory()).execute("ANSWER", "req", "token", "answer", answer)
    assert second.result.fact_version == first.result.fact_version
    replay = CoreSessionService(store, factory()).execute("ANSWER", "req", "token", "answer", answer)
    assert replay == second
    assert store.row["state_version"] == second.state_version
    with pytest.raises(CoreConflict):
        CoreSessionService(store, factory()).execute("ANSWER", "req", "token", "answer",
            answer.model_copy(update={"answer_value": "changed"}))
    with pytest.raises(CoreMissing):
        CoreSessionService(store, factory()).execute("READ", "req", "other", None, None)


def test_stale_generation_and_question_never_mutate():
    store = Store()
    svc = CoreSessionService(store, factory())
    first = svc.execute("EVALUATE", "req", "token", "start", CoreEvaluate(expected_version=0, case_input=_c01_case()))
    before = copy.deepcopy(store.row)
    for answer in [CoreAnswer(expected_version=2, question_id="old", answer_value="UNKNOWN"),
                   CoreAnswer(expected_version=1, question_id="old", answer_value="UNKNOWN")]:
        with pytest.raises(CoreConflict):
            svc.execute("ANSWER", "req", "token", "answer", answer)
        assert store.row == before


def test_corrupt_persisted_receipt_is_unavailable_not_an_uncaught_validation_error():
    from eng01.application import CoreUnavailable
    store = Store()
    body = CoreEvaluate(expected_version=0, case_input=_c01_case())
    svc = CoreSessionService(store, factory())
    svc.execute("EVALUATE", "req", "token", "start", body)
    store.receipts[sha256(b"start").hexdigest()]["receipt"]["state_version"] = -1
    with pytest.raises(CoreUnavailable):
        svc.execute("EVALUATE", "req", "token", "start", body)
