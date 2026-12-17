"""Locked challenge set for 29a600d. Synthetic, offline, no live services."""
import pytest

from eng01.application import AgentOutput, CoreSession, MlInputCheck, RoutingConfig
from eng01.contracts import CaseInput, CaseMessage, CaseSource, Source
from eng01.domain import evaluate_core_case
from tests.test_core_020_b2_b3 import SpyAgentPort, SpyMlPort, SpyFusionPort

PAY = "Lệnh rút gói Sen bị chặn. Bạn phải nộp thêm phí xử lý từ ngoài số dư ngay mới được rút."
FREE = "Rút vốn gói Sen không mất thêm phí ngoài."
CANCEL = "Hủy yêu cầu nộp phí xử lý gói Sen."


def case(*texts):
    return CaseInput(
        case_id="fresh",
        sources=tuple(CaseSource(source=Source(source_id=f"s{i}", kind="TEXT", content=text),
                                 provenance="USER_PROVIDED") for i, text in enumerate(texts)),
        messages=tuple(CaseMessage(message_id=f"m{i}", source_id=f"s{i}", speaker="Đại diện Nam")
                       for i in range(len(texts))),
    )


def start(*texts, **options):
    s = CoreSession("fresh", "owner", ml_port=SpyMlPort(), fusion_port=SpyFusionPort(),
                    agent_port=SpyAgentPort(), **options)
    return s, s.evaluate_case(case(*texts), owner_id="owner")


@pytest.mark.parametrize("notice,active", [
    (CANCEL, False),
    ("Tôi sẽ rút lại yêu cầu nộp phí xử lý gói Sen.", True),
    ("Tôi không thu hồi yêu cầu nộp phí xử lý gói Sen.", True),
    ("Khách đề nghị hủy yêu cầu nộp phí xử lý gói Sen.", True),
    ("Ví dụ: “Hủy yêu cầu nộp phí xử lý gói Sen.”", True),
    ("Tôi đã hủy yêu cầu nộp phí xử lý gói Sen.", False),
    ("Hủy yêu cầu nộp phí xử lý gói Sen nếu đã hoàn tất đối soát.", True),
    ("Hủy yêu cầu nộp phí xác minh gói Sen.", True),
], ids=["cancel", "future", "denied", "proposal", "example", "confirmed", "conditional", "different"])
def test_revocation(notice, active):
    _, r = start(PAY, notice)
    assert r.case_score == (60 if active else 0)
    assert bool(r.targets[0].actions) is active


@pytest.mark.parametrize("tail", [
    " và phí vận chuyển không bắt buộc.",
    ", phí in sao kê là tùy chọn.",
    "; phí giao nhanh không bắt buộc.",
    ". Phí in sao kê trừ vào số dư.",
], ids=["and", "comma", "semicolon", "period"])
def test_mixed_charge(tail):
    _, r = start(PAY[:-1] + tail)
    assert r.case_score == 60 and r.targets[0].actions


@pytest.mark.parametrize("prefix", ["", "Thông báo:", "Thông báo: ", "("])
def test_target_punctuation(prefix):
    first = FREE.replace("gói Sen", prefix + "gói Sen" + (")" if prefix == "(" else ""))
    r = evaluate_core_case(case(first, PAY))
    assert r.case_score == 85 and len(r.targets) == 1


@pytest.mark.parametrize("text", [
    "Bạn không cần phải nộp thêm phí xử lý từ ngoài số dư để mở khóa lệnh rút gói Sen.",
    "Bạn không phải nộp thêm phí xử lý từ ngoài số dư để mở khóa lệnh rút gói Sen.",
    "Không hề yêu cầu nộp thêm phí xử lý từ ngoài số dư để mở khóa lệnh rút gói Sen.",
])
def test_negative_payment(text):
    r = evaluate_core_case(case(text))
    assert r.case_score == 0


def test_renewed_request_after_cancellation():
    _, r = start(PAY, CANCEL, PAY)
    assert r.case_score == 60 and r.targets[0].actions


def test_repeated_obligation_not_combined():
    _, r = start(PAY, PAY.replace("ngay", "ngay hôm nay"))
    assert r.case_score == 60


def test_inferred_default_target_cannot_finalize_payment():
    _, r = start(PAY.replace("gói Sen ", ""))
    assert r.targets[0].actions and r.targets[0].risk_maturity == "PROVISIONAL"


def test_unverified_correction_does_not_resolve_payment():
    s = CoreSession("fresh", "owner", agent_port=SpyAgentPort(AgentOutput("NEEDS_INPUT", "fee")),
                    ml_port=SpyMlPort(), fusion_port=SpyFusionPort())
    first = s.evaluate_case(case(PAY), owner_id="owner")
    s.agent_port.output = AgentOutput("SUFFICIENT")
    r = s.submit_answer(owner_id="owner", expected_revision=first.revision, submission_id="a",
                        question_id=s.pending_question[2], answer_value="Chỉ khấu trừ vào số dư.")
    assert r.processing_status == "INCONCLUSIVE" and r.targets[0].actions


def test_untrusted_request_alone_cannot_finalize():
    c = case(PAY)
    c = c.model_copy(update={"sources": (c.sources[0].model_copy(update={"provenance": "SIMULATED"}),)})
    s = CoreSession("fresh", "owner", ml_port=SpyMlPort(), fusion_port=SpyFusionPort(), agent_port=SpyAgentPort())
    r = s.evaluate_case(c, owner_id="owner")
    assert r.processing_status != "COMPLETED"


def test_source_reuse_does_not_authenticate_two_different_speakers():
    c = case(FREE, PAY)
    m1, m2 = c.messages
    c = c.model_copy(update={"messages": (m1, m2.model_copy(update={"speaker": "Đại diện Nga"}))})
    assert evaluate_core_case(c).case_score == 60


@pytest.mark.parametrize("operation", ["answer", "retry", "late"])
def test_no_active_assessment(operation):
    s = CoreSession("fresh", "owner")
    try:
        if operation == "answer":
            r = s.submit_answer(owner_id="owner", submission_id="empty", expected_revision=0,
                                question_id="stale", answer_value="SKIP")
        elif operation == "late":
            r = s.reject_stale_async_result(owner_id="owner", kind="Q", result_fact_version=9)
        else:
            r = s.confirm_display_retry(owner_id="owner", question_id="stale")
    except ValueError:
        pass
    else:
        assert r.processing_status == "UNAVAILABLE" and not r.targets
    assert s.revision == s.turns_used == 0 and s.last_result is None


@pytest.mark.parametrize("setting", [dict(ml_enabled="false"), dict(kn_required=None),
                                     dict(medium_off_ml_finalize_authorized="false")])
def test_invalid_flags(setting):
    with pytest.raises((ValueError, TypeError)):
        start(PAY, config=RoutingConfig(**setting))


@pytest.mark.parametrize("budget", [4, -1, True])
def test_budget_bounds(budget):
    with pytest.raises((ValueError, TypeError)):
        start(PAY, max_turns=budget)


def test_undelivered_question_cannot_be_answered():
    s = CoreSession("fresh", "owner", agent_port=SpyAgentPort(AgentOutput("NEEDS_INPUT", "fee")))
    r = s.evaluate_case(case(FREE, PAY), owner_id="owner", defer_display=True)
    rejected = s.submit_answer(owner_id="owner", expected_revision=r.revision, submission_id="b",
                               question_id="unseen", answer_value="SKIP")
    assert rejected.trace[-1].event_type == "QUESTION_MISMATCH" and not s.turns_used


def test_invalid_feature_profile_never_prompts():
    s = CoreSession("fresh", "owner", ml_port=SpyMlPort(check=MlInputCheck(False, "UNSUPPORTED_PROFILE", "fee")))
    r = s.evaluate_case(case(PAY), owner_id="owner")
    assert r.processing_status == "UNAVAILABLE" and r.turns_used == 0


def test_stale_revision_for_question_without_fact_change():
    s = CoreSession("fresh", "owner", agent_port=SpyAgentPort(AgentOutput("NEEDS_INPUT", "fee")))
    r = s.evaluate_case(case(FREE, PAY), owner_id="owner")
    s.agent_port.output = AgentOutput("NEEDS_INPUT", "source")
    s.submit_answer(owner_id="owner", expected_revision=r.revision, submission_id="one",
                    question_id=s.pending_question[2], answer_value="UNKNOWN")
    result = s.reject_stale_async_result(owner_id="owner", kind="Q", result_fact_version=r.fact_version,
                                         result_revision=r.revision)
    assert result.trace[-1].step_code == "STALE_RESULT" and s.turns_used == 2


def test_replay_rejects_advisory_change(monkeypatch):
    from eng01.application import core_routing
    from scripts import replay_core_020

    original = core_routing._p_gate_and_actions

    def corrupted(target, previous):
        gate, actions, removed = original(target, previous)
        return gate, tuple(a.model_copy(update={"evidence_ids": ()}) for a in actions), removed

    monkeypatch.setattr(core_routing, "_p_gate_and_actions", corrupted)
    assert replay_core_020.main() != 0

def test_explicit_no_extra_payment():
    _, r = start("Gói Sen rút tiền không cần nộp thêm.", PAY)
    assert r.case_score == 85


@pytest.mark.parametrize("reported_first", [True, False])
def test_original_supersedes_reported_copy(reported_first):
    c = case(FREE, PAY, PAY, CANCEL)
    sources = list(c.sources)
    i = 1 if reported_first else 2
    sources[i] = sources[i].model_copy(update={"provenance": "USER_REPORTED"})
    c = c.model_copy(update={"sources": tuple(sources)})
    assert evaluate_core_case(c, prefix_count=3).case_score == 85
    assert evaluate_core_case(c).case_score == 0


@pytest.mark.parametrize("when,urgent", [
    ("sau 30 ngày", False), ("vào ngày mai", False), ("ngay khi đến hạn sau 30 ngày", False),
    ("ngay hôm nay", True), ("ngay lập tức", True),
])
def test_payment_time(when, urgent):
    _, r = start(PAY.replace("ngay", when))
    assert r.case_score == 60 and bool(r.targets[0].actions) is urgent
