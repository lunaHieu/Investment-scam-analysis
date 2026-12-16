"""Development pairs for speech scope, explicit uncertainty and policy isolation."""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

FIX = Path(__file__).parent / "fixtures/fin_scope_v1"


def read_locked(name):
    path = FIX / (name + ".json")
    assert sha256(path.read_bytes()).hexdigest() == (FIX / (name + ".sha256")).read_text().strip()
    return json.loads(path.read_text("utf8"))


@pytest.mark.parametrize("case", read_locked("dev"), ids=lambda c: c["id"])
def test_development_scope(case):
    normalized = normalize_request(AnalyzeRequest(text=case["text"]))
    result = FinUrlExtractor().extract(normalized)
    observations = [o for o in result.observations if o.rule_id == case["rule_id"]]
    assert len(observations) == case["expected_observations"]
    verdicts = [v for v in result.scope_assessments if v.rule_id == case["rule_id"]]
    assert [v.state for v in verdicts] == case["expected_states"]
    for verdict in verdicts:
        assert verdict.reason and verdict.evidence
        assert bool(verdict.missing_fields) == (verdict.state == "UNKNOWN")
        for span in verdict.evidence:
            assert span.source_id == "text"
            assert case["text"][span.start:span.end] == span.matched_text
    assert not result.matches and not result.complete
    assert all(not row.enabled and not row.policy_eligible for row in result.coverage)

@pytest.mark.parametrize("target,expected", [("khoản đầu tư này", "EXCLUDED"), ("gói KHAC", "PRESENT")])
def test_deictic_correction_does_not_become_a_named_other_investment(target, expected):
    text = ("Để nạp vốn gói DEV42, chuyển tiền vào tài khoản cá nhân của tôi. "
            f"Đính chính: {target} chỉ nhận qua tài khoản công ty, chỉ dẫn cá nhân vừa rồi đã bị hủy.")
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=text)))
    scope, = [v for v in result.scope_assessments if v.rule_id == "FIN_R04"]
    assert scope.state == expected


def test_failed_scope_component_cannot_leave_confirmed_scope_output(monkeypatch):
    import eng01.infrastructure.fin_url_extractor as adapter
    def fail(_):
        raise ValueError("scope unavailable")
    monkeypatch.setattr(adapter, "assess_fin_scope", fail)
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text="xin chào")))
    assert not result.scope_assessments and not result.matches and not result.complete
    assert all(row.state == "UNAVAILABLE" for row in result.coverage if row.rule_id.startswith("FIN_") and row.rule_id != "FIN_R01")


def test_fabricated_scope_locator_stops_analysis(monkeypatch):
    import eng01.infrastructure.fin_url_extractor as adapter
    from eng01.application import AnalysisService
    from eng01.application.ports import AnalysisUnavailableError
    from types import SimpleNamespace
    proof = SimpleNamespace(source_id="text", start=-1, end=2, matched_text="fake")
    monkeypatch.setattr(adapter, "assess_fin_scope", lambda _: (SimpleNamespace(evidence=(proof,)),))
    with pytest.raises(AnalysisUnavailableError):
        AnalysisService(extractor=FinUrlExtractor()).execute(AnalyzeRequest(text="xin chào"))


@pytest.mark.parametrize("text,state", [
    ("Hãy đầu tư gói QUOTE1, chúng tôi sẽ giao dịch thay bạn theo lệnh trong nhóm. Giờ mở cửa được ghi là “09:00”.", "PRESENT"),
    ("“Thông tin. Hãy đầu tư gói QUOTE2, chúng tôi sẽ giao dịch thay bạn theo lệnh trong nhóm.”", "UNKNOWN"),
])
def test_quotes_bind_only_to_their_source_interval(text, state):
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=text)))
    verdict, = [v for v in result.scope_assessments if v.rule_id == "FIN_R03"]
    assert verdict.state == state
