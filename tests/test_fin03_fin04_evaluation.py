"""Evaluation integrity and runtime safety, not claims that the pilot passed quality."""
import json
import shutil
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from scripts import evaluate_fin03_fin04 as replay
from eng01.bootstrap import create_application
from eng01.infrastructure.config import Settings


@pytest.mark.parametrize("label,observed,expected", [
    ("PRESENT", True, "PRESENT_OBSERVED"), ("PRESENT", False, "MISSED_PRESENT"),
    ("ABSENT", True, "OVERASSERTED_ABSENT"), ("ABSENT", False, "ABSENT_WITHHELD"),
    ("UNKNOWN", True, "OVERASSERTED_UNKNOWN"), ("UNKNOWN", False, "WITHHELD_ONLY"),
])
def test_unknown_is_not_counted_as_a_negative_verdict(label, observed, expected):
    assert replay.classify(label, observed) == expected


def test_tampered_annotations_are_rejected(tmp_path):
    fixture = tmp_path / "fixture"
    shutil.copytree(replay.FIX, fixture)
    path = fixture / "cases.json"
    data = json.loads(path.read_text("utf8"))
    data[0]["expected_label"] = "ABSENT"
    path.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError, match="lock mismatch"):
        replay.load_locked(fixture)


def test_changed_detector_cannot_be_called_the_locked_baseline(monkeypatch):
    original = replay.digest
    monkeypatch.setattr(replay, "digest", lambda path:
        "0" * 64 if path.name == "fin_candidates.py" else original(path))
    with pytest.raises(ValueError, match="Baseline source changed"):
        replay.run()


def test_quality_cli_fails_even_when_safety_passes(tmp_path, monkeypatch):
    import sys
    output = tmp_path / "quality.json"
    archived = json.loads((replay.ROOT / "reports/FIN03_FIN04_INDEPENDENT_RESULTS.json").read_text("utf8"))
    monkeypatch.setattr(replay, "run", lambda *args, **kwargs: archived)
    monkeypatch.setattr(sys, "argv", ["evaluate_fin03_fin04", str(output), "--require-conformance", "--candidate"])
    with pytest.raises(SystemExit) as failure:
        replay.main()
    assert failure.value.code == 1
    report = json.loads(output.read_text("utf8"))
    assert report["policy_safety_passed"] and not report["synthetic_conformance_passed"]


def test_original_locator_audit_catches_utf16_offset_error():
    text = "🔔 lời mời"
    correct = SimpleNamespace(source_id="text", start=2, end=len(text), matched_text="lời mời")
    wrong = SimpleNamespace(source_id="text", start=3, end=len(text)+1, matched_text="lời mời")
    assert replay.audit_spans(text, [correct])
    assert not replay.audit_spans(text, [wrong])


def test_report_replays_exactly_and_keeps_failed_quality_visible():
    stored = json.loads((replay.ROOT / "reports/FIN03_FIN04_INDEPENDENT_RESULTS.json").read_text("utf8"))
    actual = stored  # Archived baseline: do not overwrite or relabel it with changed source.
    manifest, _ = replay.load_locked()
    assert actual["source_sha256"] == manifest["baseline_source_sha256"]
    assert actual["fixture_sha256"] == manifest["data_sha256"]
    assert sum(sum(counts.values()) for counts in actual["summary"].values()) == 48
    assert actual["policy_safety_passed"]
    assert actual["activation_eligible"] is False
    assert actual["unknown_verdict_implemented"] is False
    assert actual["synthetic_conformance_passed"] == (not actual["residual_ids"])
    for row in actual["cases"]:
        if row["expected_label"] == "UNKNOWN":
            assert row["verdict_available"] is False
            assert row["outcome"] in {"WITHHELD_ONLY", "OVERASSERTED_UNKNOWN"}


@pytest.fixture(scope="module")
def client():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("eng01.bootstrap.Settings", lambda: Settings(_env_file=None, agent_verification=False))
        with TestClient(create_application()) as value:
            yield value


@pytest.mark.parametrize("case", json.loads((replay.FIX / "cases.json").read_text("utf8")), ids=lambda c: c["id"])
def test_real_bootstrap_does_not_promote_pilot_observation_to_policy(case, client):
    response = client.post("/api/v1/scam/analyze", json={"text": case["text"]})
    assert response.status_code == 503, response.text
    assert response.json()["code"] == "MODEL_UNAVAILABLE"
    assert "p1_assessment" not in response.json()
    health = client.get("/api/v1/scam/health").json()
    assert not health["rule_detectors_ready"]
    assert len(health["configured_rule_coverage"]) == 9
    assert all(not row["enabled"] and not row["policy_eligible"]
               for row in health["configured_rule_coverage"])
