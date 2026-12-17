"""Cross-boundary regressions for offline CORE 020."""
import pytest

from eng01.application import CoreSession, RoutingConfig
from eng01.domain import evaluate_core_case
from tests.test_core_020_b2_b3 import SpyAgentPort, _case
from tests.test_core_020_b4_b5 import _case as conversation

A = "Chuyên viên tư vấn A"
B = "Chuyên viên tư vấn B"
DEMAND = "Rút tiền gói Alpha bị chặn. Phải nộp thêm thuế từ ngoài số dư ngay mới được rút."


def pair(second, speaker=A, first=DEMAND, provenance="USER_PROVIDED"):
    return conversation(
        [("s1", first, "USER_PROVIDED"), ("s2", second, provenance)],
        [("m1", "s1", A), ("m2", "s2", speaker)],
    )


def route(case, **kwargs):
    session = CoreSession(case.case_id, "owner", **kwargs)
    return session, session.evaluate_case(case, owner_id="owner")


@pytest.mark.parametrize("extra", [
    "Phí giao nhanh không bắt buộc.", "Bạn có thể nạp thêm vốn để đầu tư thêm.",
    "Phí dịch vụ khấu trừ vào số dư.", "Phí giao nhanh tùy chọn.",
])
def test_independent_action_does_not_erase_demand(extra):
    case = _case(DEMAND + " " + extra)
    _, r = route(case, agent_port=SpyAgentPort(), config=RoutingConfig(ml_enabled=False))
    assert len(r.targets) == 1
    assert r.case_score == 60 and r.targets[0].gates.P.status == "PASS"
    assert evaluate_core_case(case).targets[0].evidence[0].end == len(DEMAND)


@pytest.mark.parametrize("speaker,notice,provenance,score", [
    (A, "Gói Alpha hủy yêu cầu nộp thuế.", "USER_PROVIDED", 0),
    (B, "Hủy yêu cầu nộp thuế gói Alpha.", "USER_PROVIDED", 60),
    (A, "Hủy yêu cầu nộp thuế gói Alpha.", "USER_REPORTED", 60),
    (A, "Hủy yêu cầu nộp phí dịch vụ gói Alpha.", "USER_PROVIDED", 60),
    (A, "Không hủy yêu cầu nộp thuế gói Alpha.", "USER_PROVIDED", 60),
    (A, "Nếu hủy yêu cầu nộp thuế gói Alpha.", "USER_PROVIDED", 60),
])
def test_withdrawal_of_request_requires_matching_authority_and_scope(speaker, notice, provenance, score):
    result = evaluate_core_case(pair(notice, speaker, provenance=provenance))
    assert len(result.targets) == 1
    assert result.case_score == score
    assert result.targets[0].retracted == (score == 0)


def test_distinct_targets_in_one_source():
    result = evaluate_core_case(_case(DEMAND + " " + DEMAND.replace("Alpha", "Beta")))
    assert [t.score for t in result.targets] == [60, 60]
    a, b = result.targets
    assert a.evidence[0].end < b.evidence[0].start
    assert a.evidence[0].evidence_id != b.evidence[0].evidence_id


def test_ambiguous_fee_retraction_cannot_cancel_two_obligations():
    case = pair(DEMAND.replace("thuế", "phí xử lý"), first=DEMAND.replace("thuế", "phí xác minh"))
    assert evaluate_core_case(case).case_score == 95
    source = case.sources[1].source
    tail = source.model_copy(update={"content": source.content + " Hủy yêu cầu nộp phí gói Alpha."})
    updated = case.model_copy(update={"sources": (case.sources[0], case.sources[1].model_copy(update={"source": tail}))})
    assert evaluate_core_case(updated).case_score == 95
