"""Locked 210-case hardening v6 confirmation archive and candidate replay."""
import json
import sys

import pytest

from eng01.application import AnalysisService, ModelUnavailableError
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor
from scripts import evaluate_fin_scope as scope_replay

ROOT = scope_replay.ROOT
FIX = ROOT / "tests/fixtures/fin_trust_hardening_v6"
CASES = json.loads((FIX / "confirmation.json").read_text("utf8"))


def test_hardening_v6_lock_and_disjoint_texts():
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    for split, count in manifest["counts"].items():
        path = FIX / f"{split}.json"
        rows = json.loads(path.read_text("utf8"))
        assert scope_replay.digest(path) == manifest["data_sha256"][split]
        assert len(rows) == len({r["id"] for r in rows}) == count
        for row in rows:
            for e in row["evidence"]:
                assert row["text"][e["start"]:e["end"]] == e["text"]
    dev = json.loads((FIX / "dev.json").read_text("utf8"))
    assert not {r["text"] for r in dev} & {r["text"] for r in CASES}


def test_hardening_v6_first_confirmation_is_preserved(tmp_path, monkeypatch):
    stored = json.loads((ROOT / "reports/FIN_TRUST_HARDENING_V1_6_RESULTS.json").read_text("utf8"))
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    assert stored["source_sha256"] == manifest["candidate_source_sha256"]
    assert stored["fixture_sha256"] == manifest["data_sha256"]
    assert stored["residual_ids"] == ["C6-04E-08", "C6-04E-16", "C6-04E-24", "C6-04E-32"]
    assert stored["policy_safety_passed"] and not stored["activation_eligible"]

    out_path = tmp_path / "v6_candidate.json"
    monkeypatch.setattr(sys, "argv", ["evaluate_fin_scope", str(out_path), "--fixture", str(FIX), "--candidate"])
    scope_replay.main()
    candidate_report = json.loads(out_path.read_text("utf8"))
    assert candidate_report["policy_safety_passed"] and not candidate_report["activation_eligible"]


@pytest.mark.parametrize("case", CASES[:12], ids=lambda c: c["id"])
def test_hardening_v6_gate1_fail_closed_sample(case):
    extractor = FinUrlExtractor()
    request = AnalyzeRequest(text=case["text"])
    result = extractor.extract(normalize_request(request))
    assert not result.matches and not result.complete
    assert len(result.coverage) == 9
    assert all(not c.enabled and not c.policy_eligible for c in result.coverage)
    with pytest.raises(ModelUnavailableError):
        AnalysisService(extractor=extractor).execute(request)
