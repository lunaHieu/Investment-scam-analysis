"""Unit tests for the FIN03/04 scope evaluation and scoring tool."""
import json
import sys

from scripts import evaluate_fin_scope as scorer


def test_wilson_ci_bounds_and_zero_denominator():
    assert scorer.wilson_ci(0, 0) == [0.0, 0.0]
    low, high = scorer.wilson_ci(35, 35)
    assert 85.0 <= low < 95.0 and high == 100.0


def test_score_cases_confusion_matrix_macro_f1_and_multistate():
    cases = [
        {"split": "confirmation", "rule_id": "FIN_R03", "expected_states": ["PRESENT"], "actual_states": ["PRESENT"], "matched": True, "evidence_valid": True, "policy_safe": True},
        {"split": "confirmation", "rule_id": "FIN_R03", "expected_states": ["EXCLUDED"], "actual_states": ["PRESENT"], "matched": False, "evidence_valid": True, "policy_safe": True},
        {"split": "confirmation", "rule_id": "FIN_R03", "expected_states": ["UNKNOWN"], "actual_states": ["UNKNOWN"], "matched": True, "evidence_valid": True, "policy_safe": True},
        {"split": "confirmation", "rule_id": "FIN_R03", "expected_states": ["EXCLUDED", "PRESENT"], "actual_states": ["EXCLUDED", "PRESENT"], "matched": True, "evidence_valid": True, "policy_safe": True},
        {"split": "dev", "rule_id": "FIN_R03", "expected_states": ["PRESENT"], "actual_states": ["PRESENT"], "matched": True, "evidence_valid": True, "policy_safe": True},
    ]
    metrics = scorer.score_cases(cases, split="confirmation")
    assert metrics["total"] == 4
    assert metrics["matched"] == 3
    r03 = metrics["by_rule"]["FIN_R03"]
    assert r03["per_state"]["PRESENT"]["tp"] == 1
    assert r03["per_state"]["PRESENT"]["fp"] == 1
    assert r03["per_state"]["PRESENT"]["precision"] == 50.0
    assert r03["per_state"]["EXCLUDED"]["fn"] == 1
    assert r03["per_state"]["UNKNOWN"]["f1"] == 100.0
    assert r03["multi_state"] == {"total": 1, "matched": 1}
    assert r03["confusion_matrix"] == {"EXCLUDED->PRESENT": 1, "PRESENT->PRESENT": 1, "UNKNOWN->UNKNOWN": 1}


def test_cli_metrics_and_custom_splits(tmp_path, monkeypatch):
    out_path = tmp_path / "challenge_metrics.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "evaluate_fin_scope",
            str(out_path),
            "--fixture",
            str(scorer.ROOT / "tests/fixtures/fin_trust_challenge_v1"),
            "--splits",
            "challenge",
            "--candidate",
            "--metrics",
        ],
    )
    scorer.main()
    report = json.loads(out_path.read_text("utf8"))
    assert report["summary"]["challenge"]["total"] == 24
    assert "metrics" in report and "challenge" in report["metrics"]
    assert "FIN_R03" in report["metrics"]["challenge"]["by_rule"]
    assert "FIN_R04" in report["metrics"]["challenge"]["by_rule"]
