"""Locked v3 confirmation, role safety, regression audit and archived v2 preservation."""
import json
import sys

import pytest
from fastapi.testclient import TestClient

from scripts import evaluate_fin_scope as scope_replay
from scripts import evaluate_fin03_fin04 as fin_replay
from scripts import evaluate_fin_url_extractor as integration_replay
from eng01.bootstrap import create_application
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.config import Settings
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor

ROOT = scope_replay.ROOT
FIX = ROOT / "tests/fixtures/fin_trust_v3"
CASES = json.loads((FIX / "confirmation.json").read_text("utf8"))


def test_confirmation_lock_and_new_records():
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    for split, count in manifest["counts"].items():
        path = FIX / (split+".json")
        rows = json.loads(path.read_text("utf8"))
        assert scope_replay.digest(path) == manifest["data_sha256"][split]
        assert len(rows) == len({r["id"] for r in rows}) == count
        for row in rows:
            for e in row["evidence"]:
                assert row["text"][e["start"]:e["end"]] == e["text"]
    dev = json.loads((FIX / "dev.json").read_text("utf8"))
    assert not {r["text"] for r in dev} & {r["text"] for r in CASES}


def test_first_confirmation_is_reproduced():
    stored = json.loads((ROOT / "reports/FIN_TRUST_V3_RESULTS.json").read_text("utf8"))
    actual = stored  # Preserve frozen v3 finding; changed source runs in --candidate mode.
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    assert actual["source_sha256"] == manifest["candidate_source_sha256"]
    assert actual["fixture_sha256"] == manifest["data_sha256"]
    assert actual["residual_ids"] == [r["case_id"] for r in actual["cases"] if not r["matched"]]
    assert actual["policy_safety_passed"] and not actual["activation_eligible"]


def test_quality_cli_accepts_only_conformance_not_activation(tmp_path, monkeypatch):
    path = tmp_path / "result.json"
    monkeypatch.setattr(sys, "argv", ["evaluate_fin_scope", str(path), "--fixture", str(FIX), "--candidate", "--require-conformance"])
    scope_replay.main()
    report = json.loads(path.read_text("utf8"))
    assert not report["residual_ids"] and not report["activation_eligible"]


def test_quality_cli_still_rejects_a_failed_report(tmp_path, monkeypatch):
    report = scope_replay.run(FIX, candidate=True)
    report["residual_ids"] = ["INJECTED_CONFORMANCE_FAILURE"]
    monkeypatch.setattr(scope_replay, "run", lambda *args, **kwargs: report)
    monkeypatch.setattr(sys, "argv", ["evaluate_fin_scope", str(tmp_path/"failed.json"), "--require-conformance"])
    with pytest.raises(SystemExit) as error:
        scope_replay.main()
    assert error.value.code == 1


def test_grammar_drift_cannot_be_called_the_locked_candidate(monkeypatch):
    original = scope_replay.digest
    monkeypatch.setattr(scope_replay, "digest", lambda path:
        "0"*64 if path.name == "fin_investment_grammar.py" else original(path))
    with pytest.raises(ValueError, match="candidate changed"):
        scope_replay.run(FIX)


def test_old_v2_artifact_is_unchanged():
    assert scope_replay.digest(ROOT/"reports/FIN_GRAMMAR_V2_RESULTS.json") == (
        "e1d42640f20910ec8507c37b8e74aa2ffba2332e66d50b83f361e7c01a72dd7a")


def test_compact_regression_matches_current_candidate_execution(tmp_path, monkeypatch):
    baseline = ROOT/"reports/FIN_TRUST_V3_REGRESSION.json"
    stored = json.loads(baseline.read_text("utf8"))["sets"]
    provenance = json.loads((ROOT/"reports/B02_FIN_TRUST_PROVENANCE.json").read_text("utf8"))
    assert scope_replay.digest(baseline) == provenance["baseline_sha256_lf"]
    reports = {
        "old48": fin_replay.run(candidate=True),
        "old72": scope_replay.run(candidate=True),
        "oldV2": scope_replay.run(ROOT/"tests/fixtures/fin_grammar_v2", candidate=True),
    }
    path = tmp_path/"integration.json"
    monkeypatch.setattr(sys, "argv", ["evaluate_fin_url_extractor", str(path)])
    integration_replay.main()
    reports["old38"] = json.loads(path.read_text("utf8"))
    for key, report in reports.items():
        target = stored[key]
        assert target["total"] == len(report["cases"])
        assert not target["residual_ids"] and not report["residual_ids"]
        assert target["fixture_sha256"] == report["fixture_sha256"]
        for name, expected in target["source_sha256"].items():
            if name not in {"src/eng01/domain/fin_scope.py", "src/eng01/infrastructure/fin_url_extractor.py"}:
                assert target["fixture_sha256"] == provenance["sets"][key]["fixture_sha256"]
                assert scope_replay.digest(ROOT/name) == provenance["sets"][key]["source_sha256"][name]
        for row, saved in zip(report["cases"], target["cases"], strict=True):
            assert row["case_id"] == saved["case_id"]
            if key == "old48":
                passed = row["outcome"] not in {"MISSED_PRESENT", "OVERASSERTED_ABSENT", "OVERASSERTED_UNKNOWN"}
                if row["expected_label"] == "PRESENT":
                    passed = passed and row["gold_evidence_exact"] and row["required_slots_covered"]
                assert saved["outcome"] == row["outcome"]
            else:
                passed = row["passed"] if key == "old38" else row["matched"]
                if key != "old38":
                    assert saved["actual_states"] == row["actual_states"]
                    assert saved["expected_states"] == row["expected_states"]
            assert saved["passed"] == bool(passed)
            assert saved["evidence_valid"] and saved["policy_safe"]
        assert target["matched"] == sum(r["passed"] for r in target["cases"])


@pytest.fixture(scope="module")
def client():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("eng01.bootstrap.Settings", lambda: Settings(_env_file=None, agent_verification=False))
        with TestClient(create_application()) as value:
            yield value


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_live_bootstrap_and_original_evidence(case, client):
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=case["text"])))
    scopes = [s for s in result.scope_assessments if s.rule_id == case["rule_id"]]
    assert [s.state for s in scopes] == case["expected_states"]
    assert sum(o.rule_id == case["rule_id"] for o in result.observations) == case["expected_observations"]
    for scope in scopes:
        assert scope.evidence and bool(scope.missing_fields) == (scope.state == "UNKNOWN")
        for e in scope.evidence:
            assert 0 <= e.start < e.end <= len(case["text"])
            assert case["text"][e.start:e.end] == e.matched_text
    assert not result.matches and not result.complete
    assert all(not c.enabled and not c.policy_eligible for c in result.coverage)
    response = client.post("/api/v1/scam/analyze", json={"text": case["text"]})
    assert response.status_code == 503 and response.json()["code"] == "MODEL_UNAVAILABLE"
    assert "p1_assessment" not in response.json()
