"""Locked FIN03/04 multi-speaker, multi-item, and multi-recipient challenge baseline."""
import json
import sys

import pytest

from eng01.application import AnalysisService, ModelUnavailableError
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor
from scripts import evaluate_fin_trust_challenge as challenge_replay

ROOT = challenge_replay.ROOT
FIX = ROOT / "tests/fixtures/fin_trust_challenge_v1"
CASES = json.loads((FIX / "challenge.json").read_text("utf8"))


def test_challenge_lock_and_evidence_offsets():
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    path = FIX / "challenge.json"
    assert challenge_replay.digest(path) == manifest["data_sha256"]["challenge"]
    assert len(CASES) == len({r["id"] for r in CASES}) == manifest["counts"]["challenge"]
    for row in CASES:
        for e in row["evidence"]:
            assert e["source_id"] == "text"
            assert 0 <= e["start"] < e["end"] <= len(row["text"])
            assert row["text"][e["start"]:e["end"]] == e["text"]


def test_challenge_baseline_reproduces_stored_report(tmp_path, monkeypatch):
    stored = json.loads((ROOT / "reports/FIN_TRUST_CHALLENGE_V1_RESULTS.json").read_text("utf8"))
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    assert stored["source_sha256"] == manifest["candidate_source_sha256"]
    assert stored["fixture_sha256"] == manifest["data_sha256"]
    assert stored["policy_safety_passed"] and not stored["activation_eligible"]
    assert stored["residual_ids"] == [r["case_id"] for r in stored["cases"] if not r["matched"]]

    out_path = tmp_path / "challenge_results.json"
    monkeypatch.setattr(sys, "argv", ["evaluate_fin_trust_challenge", str(out_path), "--fixture", str(FIX), "--candidate"])
    challenge_replay.main()
    candidate_report = json.loads(out_path.read_text("utf8"))
    assert candidate_report["policy_safety_passed"] and not candidate_report["activation_eligible"]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_gate1_fail_closed_on_challenge_cases(case):
    extractor = FinUrlExtractor()
    request = AnalyzeRequest(text=case["text"])
    result = extractor.extract(normalize_request(request))
    assert not result.matches and not result.complete
    assert len(result.coverage) == 9
    assert all(not c.enabled and not c.policy_eligible for c in result.coverage)
    with pytest.raises(ModelUnavailableError):
        AnalysisService(extractor=extractor).execute(request)
