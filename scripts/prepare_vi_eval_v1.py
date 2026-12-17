"""Prepare Vietnamese challenge set, check candidate acceptance policy, and run M1 diagnostic."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from eng01.infrastructure.ml_inference import LoadedMlBundle
from eng01.mlops.evaluation import evaluate_predictions
from eng01.mlops.vi_challenge import build_vi_challenge_dataset


def main() -> None:
    data_dir = Path("data/processed/eng01_vi_challenge_v1")
    manifest_dir = Path("data/manifests")
    manifest = build_vi_challenge_dataset(out_data_dir=data_dir, out_manifest_dir=manifest_dir)

    kaggle_bundle = Path("reports/local/ml-kaggle-v1/kaggle-output-384080124/artifacts/ml_kaggle_v1/m1_selected")
    bundle_dir = kaggle_bundle if kaggle_bundle.exists() else Path("artifacts/ml_kaggle_v1/m1_selected")
    bundle = LoadedMlBundle.load(bundle_dir, strict_version=False)

    policy = json.loads(Path("experiments/ml_kaggle_v1/acceptance_policy.json").read_text(encoding="utf-8"))

    with (data_dir / "vi_challenge.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    # Separate binary-labeled diagnostic rows vs UNKNOWN/OOS rows
    bin_rows = [r for r in rows if r["preliminary_ai_label"] in ("0", "1")]
    unk_rows = [r for r in rows if r["preliminary_ai_label"] == "UNKNOWN"]

    bin_probs = np.array([bundle.score_text(r["text"]) for r in bin_rows], dtype=np.float64)
    bin_y = np.array([int(r["preliminary_ai_label"]) for r in bin_rows], dtype=np.int64)
    overall_vi = evaluate_predictions(bin_y, bin_probs, threshold=0.50)

    by_slice = {}
    for sname in sorted({r["slice_name"] for r in bin_rows}):
        idxs = [i for i, r in enumerate(bin_rows) if r["slice_name"] == sname]
        by_slice[sname] = evaluate_predictions(bin_y[idxs], bin_probs[idxs], threshold=0.50)

    unk_scores = [{"sample_id": r["sample_id"], "score": bundle.score_text(r["text"])} for r in unk_rows]
    unk_abstained = sum(1 for x in unk_scores if 0.42 <= x["score"] <= 0.58)

    # Check candidate acceptance policy against Kaggle EN test results
    k_eval_path = Path("reports/local/ml-kaggle-v1/kaggle-output-384080124/reports/local/ml-kaggle-v1/m1_eval_results.json")
    eval_path = k_eval_path if k_eval_path.exists() else Path("reports/local/ml-kaggle-v1/m1_eval_results.json")
    en_eval = json.loads(eval_path.read_text(encoding="utf-8"))
    en_test = en_eval["test_overall"]
    c = policy["criteria"]
    policy_check = {
        "policy_id": policy["policy_id"],
        "policy_status": policy["status"],
        "sklearn_version_match": bundle.sklearn_version_match,
        "trained_sklearn_version": bundle.trained_sklearn_version,
        "runtime_sklearn_version": bundle.runtime_sklearn_version,
        "en_test_checks": {
            "fpr_at_warning_0_58": {"actual": en_test["operating_points"]["warning_0_58"]["fpr"], "limit": c["max_fpr_at_warning_0_58"], "pass": en_test["operating_points"]["warning_0_58"]["fpr"] <= c["max_fpr_at_warning_0_58"]},
            "fpr_at_high_0_80": {"actual": en_test["operating_points"]["high_0_80"]["fpr"], "limit": c["max_fpr_at_high_0_80"], "pass": en_test["operating_points"]["high_0_80"]["fpr"] <= c["max_fpr_at_high_0_80"]},
            "recall_at_warning_0_58": {"actual": en_test["operating_points"]["warning_0_58"]["recall"], "limit": c["min_recall_at_warning_0_58"], "pass": en_test["operating_points"]["warning_0_58"]["recall"] >= c["min_recall_at_warning_0_58"]},
            "coverage_outside_0_42_0_58": {"actual": en_test["coverage"], "limit": c["min_coverage_outside_0_42_0_58"], "pass": en_test["coverage"] >= c["min_coverage_outside_0_42_0_58"]},
            "ece_10": {"actual": en_test["ece_10"], "limit": c["max_ece_10"], "pass": en_test["ece_10"] <= c["max_ece_10"]},
        },
        "vi_challenge_diagnostic": {
            "binary_support": len(bin_rows),
            "overall": {k: overall_vi[k] for k in ("macro_f1", "pr_auc", "fpr", "brier", "ece_10", "coverage")},
            "by_slice": {k: {m: v[m] for m in ("support", "macro_f1", "fpr", "brier", "coverage")} for k, v in by_slice.items()},
            "unknown_oos_support": len(unk_rows),
            "unknown_oos_abstained_in_042_058": unk_abstained,
        },
    }

    out_path = Path("reports/local/ml-kaggle-v1/vi_challenge_diagnostic.json")
    out_path.write_text(json.dumps(policy_check, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(policy_check, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
