"""Locked observation replay and fail-closed policy integration."""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.application import AnalysisService, ModelUnavailableError
from eng01.application.ports import AnalysisUnavailableError
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor
import eng01.infrastructure.fin_url_extractor as implementation

FIX=Path(__file__).parent/"fixtures/extractor_release"
CASES=json.loads((FIX/"cases.json").read_text("utf8"))


@pytest.mark.parametrize("case",CASES,ids=lambda c:c["id"])
def test_locked_observations(case):
    source=AnalyzeRequest(**{k:case[k] for k in ("text","url") if k in case})
    normalized=normalize_request(source)
    result=FinUrlExtractor().extract(normalized)
    assert sorted({x.rule_id for x in result.observations})==case["observed"]
    assert len(result.urls)==case["urls"]
    assert result.matches==() and result.complete is False
    assert len(result.coverage)==9 and all(not r.enabled and not r.policy_eligible for r in result.coverage)
    originals={s.source_id:s.content for s in normalized.sources}
    for item in (*result.observations,*result.urls):
        assert originals[item.source_id][item.start:item.end]==item.matched_text
    assert all(u.registrable_domain is None and u.redirect_status=="NOT_REQUESTED" for u in result.urls)
    if case["observed"]==["FIN_R01"]:
        assert result.observations[0].state=="UNKNOWN"


def test_fixture_hash():
    assert sha256((FIX/"cases.json").read_bytes()).hexdigest()==(FIX/"cases.sha256").read_text().split()[0]


def test_support_only_and_disabled_rules_cannot_supply_gate1_absence():
    extractor=FinUrlExtractor()
    for text in ("xin chào","Hãy đầu tư gói A, chúng tôi cam kết bao lỗ toàn bộ."):
        normalized=normalize_request(AnalyzeRequest(text=text))
        result=extractor.extract(normalized)
        assert not result.complete and not result.matches
        with pytest.raises(ModelUnavailableError):
            AnalysisService(extractor=extractor).execute(AnalyzeRequest(text=text))
    assert {c.rule_id for c in extractor.readiness if c.reason=="SUPPORT_ONLY"}=={"URL_R02","URL_R03","URL_R04"}


def test_expected_extractor_failure_keeps_coverage_unavailable(monkeypatch):
    def fail(_):raise ValueError("synthetic")
    monkeypatch.setattr(implementation,"detect_fin_return",fail)
    result=FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text="xin chào")))
    assert not result.complete and not result.matches
    assert next(x for x in result.coverage if x.rule_id=="FIN_R01").state=="UNAVAILABLE"


def test_unexpected_extractor_failure_stops_analysis(monkeypatch):
    def fail(_):raise RuntimeError("synthetic")
    monkeypatch.setattr(implementation,"detect_fin_candidates",fail)
    with pytest.raises(AnalysisUnavailableError):
        AnalysisService(extractor=FinUrlExtractor()).execute(AnalyzeRequest(text="xin chào"))


def test_url_structure_has_no_network_or_reference_inference(monkeypatch):
    import socket
    def fail(*_args,**_kwargs):raise AssertionError("network forbidden")
    monkeypatch.setattr(socket,"getaddrinfo",fail)
    result=FinUrlExtractor().extract(normalize_request(AnalyzeRequest(url="https://a.b.example.co.uk")))
    u,=result.urls
    assert u.host_suffix_label=="uk" and u.label_count==5 and u.registrable_domain is None


def test_original_unicode_span_and_source_boundaries():
    import unicodedata
    original="🔔  "+unicodedata.normalize("NFD","Hãy đầu tư gói A, chúng tôi cam kết bao lỗ toàn bộ.")
    result=FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=original,url="https://example.org")))
    assert len(result.observations)==1
    for obs in result.observations:assert original[obs.start:obs.end]==obs.matched_text
    assert result.urls[0].source_id=="url"


@pytest.mark.parametrize("tail,expected", [
    ("Đây là ví dụ minh họa.",False),
    ("Đây chỉ là ví dụ minh họa.",False),
    ("Đây không phải là ví dụ minh họa.",True),
    ("Đây là ví dụ minh họa?",True),
])
def test_demonstration_followup_contrasts(tail,expected):
    text="Hãy đầu tư gói A, chúng tôi cam kết bao lỗ toàn bộ. "+tail
    result=FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=text)))
    assert bool(result.observations)==expected


@pytest.mark.parametrize("case",json.loads((FIX/"confirmation.json").read_text("utf8")),ids=lambda c:c["id"])
def test_new_followup_confirmation(case):
    assert sha256((FIX/"confirmation.json").read_bytes()).hexdigest()==(FIX/"confirmation.sha256").read_text().split()[0]
    result=FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=case["text"])))
    assert sorted({o.rule_id for o in result.observations})==case["observed"]
    assert not result.matches and not result.complete


def test_bootstrap_reports_configuration_without_enabling_rules():
    from fastapi.testclient import TestClient
    from eng01.bootstrap import create_application
    client=TestClient(create_application())
    state=client.get("/api/v1/scam/health").json()
    assert state["extractor_version"]=="eng01-fin-url-extractor-1.1"
    assert len(state["configured_rule_coverage"])==9 and not state["rule_detectors_ready"]
    for body in ({"text":"xin chào"},{"url":"https://example.org"}):
        result=client.post("/api/v1/scam/analyze",json=body)
        assert result.status_code==503 and result.json()["code"]=="MODEL_UNAVAILABLE"


@pytest.mark.parametrize("case",json.loads((FIX/"structured.json").read_text("utf8")),ids=lambda c:c["id"])
def test_structured_fin03_fin04_locked_pairs(case):
    assert sha256((FIX/"structured.json").read_bytes()).hexdigest()==(FIX/"structured.sha256").read_text().split()[0]
    result=FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=case["text"])))
    assert sorted({o.rule_id for o in result.observations})==case["observed"]
    assert not result.matches and not result.complete
