"""Fresh confirmation findings, archived artifacts and policy safety."""
import json
import sys

import pytest
from fastapi.testclient import TestClient

from scripts import evaluate_fin_scope as replay
from eng01.bootstrap import create_application
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.config import Settings
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

FIX = replay.ROOT / "tests/fixtures/fin_grammar_v2"
CASES = json.loads((FIX / "confirmation.json").read_text("utf8"))


def test_new_confirmation_is_locked_and_separate():
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    for name, count in manifest["counts"].items():
        path = FIX / (name+".json")
        assert replay.digest(path) == manifest["data_sha256"][name]
        rows = json.loads(path.read_text("utf8"))
        assert len(rows) == len({r["id"] for r in rows}) == count
        for row in rows:
            for span in row["evidence"]:
                assert row["text"][span["start"]:span["end"]] == span["text"]
    dev = json.loads((FIX / "dev.json").read_text("utf8"))
    assert not {r["text"] for r in dev} & {r["text"] for r in CASES}


def test_archived_v2_confirmation_is_not_relabeled_with_current_source():
    stored = json.loads((replay.ROOT / "reports/FIN_GRAMMAR_V2_RESULTS.json").read_text("utf8"))
    report = stored  # Preserve the frozen v2 finding; changed source is only a candidate replay.
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    assert report["source_sha256"] == manifest["candidate_source_sha256"]
    assert report["fixture_sha256"] == manifest["data_sha256"]
    assert not report["activation_eligible"] and report["policy_safety_passed"]
    assert report["residual_ids"] == [r["case_id"] for r in report["cases"] if not r["matched"]]


def test_quality_gate_rejects_a_failed_archived_report(tmp_path, monkeypatch):
    path = tmp_path / "confirmation.json"
    archived = json.loads((replay.ROOT / "reports/FIN_GRAMMAR_V2_RESULTS.json").read_text("utf8"))
    monkeypatch.setattr(replay, "run", lambda *args, **kwargs: archived)
    monkeypatch.setattr(sys, "argv", ["evaluate_fin_scope", str(path), "--fixture", str(FIX), "--require-conformance"])
    with pytest.raises(SystemExit) as error:
        replay.main()
    assert error.value.code == 1
    report = json.loads(path.read_text("utf8"))
    assert report["residual_ids"] and report["policy_safety_passed"]


def test_frozen_confirmation_rejects_changed_grammar(monkeypatch):
    original = replay.digest
    monkeypatch.setattr(replay, "digest", lambda path:
        "0"*64 if path.name == "fin_investment_grammar.py" else original(path))
    with pytest.raises(ValueError, match="candidate changed"):
        replay.run(FIX)


@pytest.mark.parametrize("name,sha", [
    ("FIN_SCOPE_V1_RESULTS.json", "ea795ef888cea651cda79affadd17452d8d67cb4ad5facc6e0be944a0b668552"),
    ("FIN03_FIN04_SCOPE_REGRESSION.json", "51d9b39757e07defe72014c92fd45d98340e67eb7f687cbbe6c8776debaf8bf0"),
    ("FIN03_FIN04_INDEPENDENT_RESULTS.json", "12e795a1ccbdec5d5dbac591d6026a567e1b0ea4f88372dfec102f69ce504122"),
])
def test_older_reports_are_not_replaced_with_current_results(name, sha):
    assert replay.digest(replay.ROOT / "reports" / name) == sha


@pytest.fixture(scope="module")
def client():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("eng01.bootstrap.Settings", lambda: Settings(_env_file=None, agent_verification=False))
        with TestClient(create_application()) as value:
            yield value


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_confirmation_spans_and_real_bootstrap_remain_fail_closed(case, client):
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=case["text"])))
    scopes = [s for s in result.scope_assessments if s.rule_id == case["rule_id"]]
    observations = [o for o in result.observations if o.rule_id == case["rule_id"]]
    assert len(observations) == sum(s.state == "PRESENT" for s in scopes)
    for scope in scopes:
        assert scope.reason and scope.evidence
        assert bool(scope.missing_fields) == (scope.state == "UNKNOWN")
        for e in scope.evidence:
            assert 0 <= e.start < e.end <= len(case["text"])
            assert case["text"][e.start:e.end] == e.matched_text
    assert not result.matches and not result.complete
    assert all(not row.enabled and not row.policy_eligible for row in result.coverage)
    response = client.post("/api/v1/scam/analyze", json={"text": case["text"]})
    assert response.status_code == 503 and response.json()["code"] == "MODEL_UNAVAILABLE"
    assert "p1_assessment" not in response.json()
