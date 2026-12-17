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
