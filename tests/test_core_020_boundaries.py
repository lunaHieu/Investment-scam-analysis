"""Cross-boundary regressions for offline CORE 020."""
import pytest

from eng01.application import (
    AgentOutput, CoreSession, FusionOutput, KnOutput, MlInputCheck, MlOutput, RoutingConfig,
)
from eng01.domain import evaluate_core_case
from tests.test_core_020_b2_b3 import SpyAgentPort, SpyFusionPort, SpyKnPort, SpyMlPort, _c01_case, _case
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


@pytest.mark.parametrize("port", [None, SpyKnPort(None), SpyKnPort(KnOutput("VALID")), SpyKnPort(KnOutput("OTHER"))])
def test_required_knowledge_cannot_be_skipped(port):
    agent = SpyAgentPort()
    _, r = route(_c01_case(), config=RoutingConfig(kn_required=True), kn_port=port, agent_port=agent)
    assert r.processing_status == "UNAVAILABLE" and agent.calls == 0
    assert r.targets[0].actions and r.targets[0].risk_maturity == "PROVISIONAL"
    assert sum(e.kn_calls for e in r.trace) == int(port is not None)


@pytest.mark.parametrize("port,value", [
    ("check", None), ("check", MlInputCheck(False, "UNSUPPORTED_PROFILE")),
    ("check", MlInputCheck(False, "MISSING", "  ")), ("check", MlInputCheck("yes")),
    ("ml", None), ("ml", MlOutput("VALID", 0.5, model_version="")),
    ("fusion", None), ("fusion", FusionOutput("VALID", "OTHER")),
    ("agent", None), ("agent", AgentOutput("SUFFICIENT", conflicts=None)),
    ("agent", AgentOutput("NEEDS_INPUT", proposed_question_field=42)),
])
def test_malformed_outputs_never_finalize_or_charge_a_turn(port, value):
    ml, fusion, agent = SpyMlPort(), SpyFusionPort(), SpyAgentPort()
    if port == "check":
        ml.check = value
    else:
        {"ml": ml, "fusion": fusion, "agent": agent}[port].output = value
    _, r = route(_case(DEMAND), ml_port=ml, fusion_port=fusion, agent_port=agent)
    assert r.processing_status == "UNAVAILABLE" and r.turns_used == 0
    assert r.targets[0].actions and r.targets[0].gates.D.status == "FAIL"
    assert any(e.step_code == "07b" for e in r.trace)


def test_low_without_exclusion_cannot_be_finalized_by_agreement():
    _, r = route(_case("Tôi đầu tư gói Alpha."), ml_port=SpyMlPort(),
                 fusion_port=SpyFusionPort(FusionOutput("VALID", "LOW")), agent_port=SpyAgentPort())
    assert r.targets[0].gates.L.status == "FAIL"
    assert r.processing_status == "INCONCLUSIVE"
