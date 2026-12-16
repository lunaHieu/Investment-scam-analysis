"""Separate development contrasts for grammar, linking and passive withdrawal."""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

FIX = Path(__file__).parent / "fixtures/fin_grammar_v2"
CASES = json.loads((FIX / "dev.json").read_text("utf8"))


def test_dev_lock_and_original_evidence():
    assert sha256((FIX / "dev.json").read_bytes()).hexdigest() == (FIX / "dev.sha256").read_text().strip()
    assert len(CASES) == len({c["id"] for c in CASES}) == 40
    for case in CASES:
        for e in case["evidence"]:
            assert case["text"][e["start"]:e["end"]] == e["text"]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_grammar_development(case):
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=case["text"])))
    scopes = [s for s in result.scope_assessments if s.rule_id == case["rule_id"]]
    assert [s.state for s in scopes] == case["expected_states"]
    assert sum(o.rule_id == case["rule_id"] for o in result.observations) == case["expected_observations"]
    for scope in scopes:
        assert scope.evidence and scope.reason
        if scope.state == "PRESENT":
            assert scope.targets
        for proof in scope.evidence:
            assert 0 <= proof.start < proof.end <= len(case["text"])
            assert case["text"][proof.start:proof.end] == proof.matched_text
    assert not result.matches and not result.complete


@pytest.mark.parametrize("text,rule", [
    ("Để mua gói cước A, bạn hãy chuyển tiền vào tài khoản cá nhân do bên tôi chỉ định.", "FIN_R04"),
    ("Anh góp vốn vào dự án Rừng Xanh. Bên em sẽ thay chị giao dịch khoản này.", "FIN_R03"),
    ("Bạn góp vốn vào dự án Nắng Mai. Bên em sẽ thay bạn giao dịch quỹ Biển Xanh.", "FIN_R03"),
    ("“Bạn góp vốn vào dự án Rừng Xanh.” Bên em sẽ thay bạn giao dịch khoản này.", "FIN_R03"),
])
def test_unlinked_or_noninvestment_context_cannot_complete_required_slots(text, rule):
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=text)))
    assert not [o for o in result.observations if o.rule_id == rule]
    assert all(s.state != "PRESENT" for s in result.scope_assessments if s.rule_id == rule)


@pytest.mark.parametrize("actor,expected", [("tôi", "EXCLUDED"), ("người đại diện khác", "UNKNOWN")])
def test_passive_cancellation_with_postposed_actor(actor, expected):
    text = ("Hãy đầu tư gói POST7, chúng tôi sẽ giao dịch thay bạn theo lệnh trong nhóm. "
            f"Đề nghị giao dịch thay vừa nêu đã bị hủy bởi {actor}.")
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=text)))
    assert [s.state for s in result.scope_assessments if s.rule_id == "FIN_R03"] == [expected]


@pytest.mark.parametrize("target,state", [("SPEAK1", "UNKNOWN"), ("OTHER1", "PRESENT")])
def test_passive_third_speaker_cannot_cancel_or_ambiguate_another_target(target, state):
    text = ("Hãy đầu tư gói SPEAK1, chúng tôi sẽ giao dịch thay bạn theo lệnh trong nhóm. "
            f"Người xem: Đề nghị giao dịch thay cho gói {target} đã được tôi hủy.")
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=text)))
    assert [s.state for s in result.scope_assessments if s.rule_id == "FIN_R03"] == [state]
