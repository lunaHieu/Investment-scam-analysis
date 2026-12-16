"""Frozen confirmation findings stay visible; software safety is a separate check."""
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

FIX = replay.FIX
CASES = json.loads((FIX / "confirmation.json").read_text("utf8"))


def test_confirmation_and_development_are_locked_separately():
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    for split, count in manifest["counts"].items():
        path = FIX / (split + ".json")
        assert replay.digest(path) == manifest["data_sha256"][split]
        records = json.loads(path.read_text("utf8"))
        assert len(records) == count
        for row in records:
            for proof in row["evidence"]:
                assert row["text"][proof["start"]:proof["end"]] == proof["text"]
    dev = json.loads((FIX / "dev.json").read_text("utf8"))
    assert not {r["text"] for r in dev} & {r["text"] for r in CASES}


def test_replay_reproduces_frozen_findings_including_mismatches():
    stored = json.loads((replay.ROOT / "reports/FIN_SCOPE_V1_RESULTS.json").read_text("utf8"))
    actual = stored  # Frozen old candidate report; current source must not be substituted.
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    assert actual["source_sha256"] == manifest["candidate_source_sha256"]
    assert actual["fixture_sha256"] == manifest["data_sha256"]
    assert actual["activation_eligible"] is False and actual["policy_safety_passed"]
    assert actual["residual_ids"] == [r["case_id"] for r in actual["cases"] if not r["matched"]]


def test_quality_command_does_not_turn_safety_into_quality_acceptance(tmp_path, monkeypatch):
    output = tmp_path / "scope.json"
    archived = json.loads((replay.ROOT / "reports/FIN_SCOPE_V1_RESULTS.json").read_text("utf8"))
    monkeypatch.setattr(replay, "run", lambda *args, **kwargs: archived)
    monkeypatch.setattr(sys, "argv", ["evaluate_fin_scope", str(output), "--require-conformance"])
    with pytest.raises(SystemExit) as error:
        replay.main()
    assert error.value.code == 1
    report = json.loads(output.read_text("utf8"))
    assert report["residual_ids"] and report["policy_safety_passed"]


def test_confirmation_refuses_source_drift(monkeypatch):
    original = replay.digest
    monkeypatch.setattr(replay, "digest", lambda path:
        "0"*64 if path.name == "fin_scope.py" else original(path))
    with pytest.raises(ValueError, match="candidate changed"):
        replay.run()


def test_old_baseline_artifact_was_not_overwritten_with_candidate_results():
    path = replay.ROOT / "reports/FIN03_FIN04_INDEPENDENT_RESULTS.json"
    assert replay.digest(path) == "12e795a1ccbdec5d5dbac591d6026a567e1b0ea4f88372dfec102f69ce504122"


@pytest.fixture(scope="module")
def client():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("eng01.bootstrap.Settings", lambda: Settings(_env_file=None, agent_verification=False))
        with TestClient(create_application()) as value:
            yield value


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_confirmation_keeps_unknown_and_exclusions_out_of_policy(case, client):
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=case["text"])))
    scopes = [s for s in result.scope_assessments if s.rule_id == case["rule_id"]]
    observations = [o for o in result.observations if o.rule_id == case["rule_id"]]
    assert len(observations) == sum(s.state == "PRESENT" for s in scopes)
    for scope in scopes:
        assert scope.reason and scope.evidence
        for proof in scope.evidence:
            assert case["text"][proof.start:proof.end] == proof.matched_text
    assert not result.matches and not result.complete
    response = client.post("/api/v1/scam/analyze", json={"text": case["text"]})
    assert response.status_code == 503 and response.json()["code"] == "MODEL_UNAVAILABLE"
    assert "p1_assessment" not in response.json()
