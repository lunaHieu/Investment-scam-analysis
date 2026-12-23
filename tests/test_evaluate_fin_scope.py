"""Unit tests for the FIN03/04 scope evaluation and scoring tool."""
import json
import sys

from scripts import evaluate_fin_scope as scorer


def test_wilson_ci_bounds_and_zero_denominator():
    assert scorer.wilson_ci(0, 0) == [0.0, 0.0]
    low, high = scorer.wilson_ci(35, 35)
    assert 85.0 <= low < 95.0 and high == 100.0


def test_five_case_cardinality_missing_and_extra_predictions():
    # 5 cases: 3 exact, 1 missing prediction, 1 extra prediction
    cases = [
        {"split": "confirmation", "rule_id": "FIN_R03", "expected_states": ["PRESENT"], "actual_states": ["PRESENT"], "matched": True, "evidence_valid": True, "policy_safe": True},
        {"split": "confirmation", "rule_id": "FIN_R03", "expected_states": ["EXCLUDED"], "actual_states": ["EXCLUDED"], "matched": True, "evidence_valid": True, "policy_safe": True},
        {"split": "confirmation", "rule_id": "FIN_R03", "expected_states": ["UNKNOWN"], "actual_states": ["UNKNOWN"], "matched": True, "evidence_valid": True, "policy_safe": True},
        {"split": "confirmation", "rule_id": "FIN_R03", "expected_states": ["PRESENT"], "actual_states": [], "matched": False, "evidence_valid": False, "policy_safe": True},
        {"split": "confirmation", "rule_id": "FIN_R03", "expected_states": ["EXCLUDED"], "actual_states": ["EXCLUDED", "PRESENT"], "matched": False, "evidence_valid": True, "policy_safe": True},
    ]
    metrics = scorer.score_cases(cases, split="confirmation")
    assert metrics["total"] == 5 and metrics["matched"] == 3
    assert metrics["exact_match_accuracy"] == 60.0

    r03 = metrics["by_rule"]["FIN_R03"]
    assert r03["total_cases"] == 5 and r03["exact_matched_cases"] == 3
    assert r03["exact_match_accuracy"] == 60.0
    assert r03["cardinality"] == {"single_state": 3, "multi_state": 0, "missing_prediction": 1, "extra_prediction": 1}
    # Missing PRESENT -> FN=1 for PRESENT; Extra PRESENT -> FP=1 for PRESENT -> F1(PRESENT) = 50.0%
    assert r03["per_state"]["PRESENT"]["tp"] == 1
    assert r03["per_state"]["PRESENT"]["fn"] == 1
    assert r03["per_state"]["PRESENT"]["fp"] == 1
    assert r03["per_state"]["PRESENT"]["f1"] == 50.0
    assert r03["macro_f1"] < 100.0
    assert "macro_f1_ci95" not in r03


def test_evidence_and_attribution_metrics_and_not_evaluable():
    cases = [
        {
            "split": "confirmation",
            "rule_id": "FIN_R04",
            "expected_states": ["PRESENT"],
            "actual_states": ["PRESENT"],
            "matched": True,
            "evidence_valid": True,
            "policy_safe": True,
            "gold_evidence": [{"start": 0, "end": 10}],
            "scope_assessments": [{"evidence": [{"start": 0, "end": 10}]}],
        },
        {
            "split": "confirmation",
            "rule_id": "FIN_R04",
            "expected_states": ["EXCLUDED"],
            "actual_states": ["EXCLUDED"],
            "matched": True,
            "evidence_valid": True,
            "policy_safe": True,
            "gold_evidence": [{"start": 0, "end": 10}],
            "scope_assessments": [{"evidence": [{"start": 0, "end": 10}, {"start": 12, "end": 25}]}],
        },
    ]
    ev = scorer.score_cases(cases, split="confirmation")["by_rule"]["FIN_R04"]["evidence_and_attribution"]
    assert ev["evidence_offset_validity"] == {"status": "EVALUABLE", "matched": 2, "total": 2, "rate": 100.0}
    assert ev["evidence_exact_match"] == {"status": "EVALUABLE", "matched": 1, "total": 2, "rate": 50.0}
    assert ev["evidence_overlap"] == {"status": "EVALUABLE", "matched": 1, "total": 2, "rate": 50.0}
    assert ev["evidence_completeness"] == {"status": "EVALUABLE", "matched": 2, "total": 2, "rate": 100.0}
    assert ev["target_correctness"]["status"] == "NOT_EVALUABLE"
    assert ev["speaker_attribution_correctness"]["status"] == "NOT_EVALUABLE"


def test_intentionally_wrong_predictions_lower_all_metrics():
    cases = [
        {
            "split": "confirmation",
            "rule_id": "FIN_R03",
            "expected_states": ["EXCLUDED"],
            "actual_states": ["PRESENT"],
            "matched": False,
            "evidence_valid": False,
            "policy_safe": True,
            "gold_evidence": [{"start": 0, "end": 10}],
            "scope_assessments": [{"evidence": [{"start": 20, "end": 30}]}],
        }
    ]
    r03 = scorer.score_cases(cases, split="confirmation")["by_rule"]["FIN_R03"]
    assert r03["exact_match_accuracy"] == 0.0
    assert r03["macro_f1"] == 0.0
    ev = r03["evidence_and_attribution"]
    assert ev["evidence_offset_validity"]["rate"] == 0.0
    assert ev["evidence_exact_match"]["rate"] == 0.0
    assert ev["evidence_overlap"]["rate"] == 0.0
    assert ev["evidence_completeness"]["rate"] == 0.0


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
