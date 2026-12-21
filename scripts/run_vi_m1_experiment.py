"""Build eng01_vi_experiment_v1, train/calibrate M1-VI, and evaluate against approved policy."""
from __future__ import annotations

import json
import platform
import time
import tracemalloc
from pathlib import Path
from typing import Any

import numpy as np
import sklearn

from eng01.infrastructure.ml_inference import LoadedMlBundle
from eng01.mlops.evaluation import evaluate_predictions, grouped_bootstrap_ci
from eng01.mlops.export import export_bundle
from eng01.mlops.training import (
    apply_calibrator,
    build_m1_pipeline,
    extract_text_features_and_labels,
    fit_calibrator,
    load_candidate_configs,
    load_partition_rows,
    raw_positive_proba,
)
from eng01.mlops.vi_corpus import build_vi_experiment_corpus


def main() -> None:
    data_dir = Path("data/processed/eng01_vi_experiment_v1")
    manifest_dir = Path("data/manifests")
    e3_csv = Path("data/evaluation/fin_e3_public_review_v1_approved.csv")
    vi_manifest = build_vi_experiment_corpus(
        e3_approved_csv=e3_csv if e3_csv.exists() else None,
        out_data_dir=data_dir,
        out_manifest_dir=manifest_dir,
    )

    candidates = load_candidate_configs(Path("experiments/ml_kaggle_v1/m1_candidates.json"))
    policy = json.loads(Path("experiments/ml_kaggle_v1/acceptance_policy.json").read_text(encoding="utf-8"))

    train_rows = load_partition_rows(data_dir, "train")
    val_rows = load_partition_rows(data_dir, "validation")
    cal_rows = load_partition_rows(data_dir, "calibration")
    test_rows = load_partition_rows(data_dir, "test")

    x_train, y_train = extract_text_features_and_labels(train_rows, expected_partition="train")
    x_val, y_val = extract_text_features_and_labels(val_rows, expected_partition="validation")
    x_cal, y_cal = extract_text_features_and_labels(cal_rows, expected_partition="calibration")
    x_test, y_test = extract_text_features_and_labels(test_rows, expected_partition="test")

    trials: list[dict[str, Any]] = []
    models: dict[str, Any] = {}
    cals: dict[tuple[str, str], dict[str, Any]] = {}

    for cfg in candidates:
        pipe = build_m1_pipeline(cfg, seed=42).fit(x_train, y_train)
        models[cfg.candidate_id] = pipe
        cal_raw = raw_positive_proba(pipe, x_cal)
        val_raw = raw_positive_proba(pipe, x_val)
        for method in ("raw", "sigmoid", "isotonic"):
            cal_obj = fit_calibrator(method, cal_raw, y_cal, fit_split="calibration", seed=42)
            cals[(cfg.candidate_id, method)] = cal_obj
            val_probs = apply_calibrator(cal_obj, val_raw)
            m = evaluate_predictions(y_val, val_probs, threshold=0.50)
            trials.append({"candidate_id": cfg.candidate_id, "calibration_method": method, "metrics": m})

    best = min(trials, key=lambda t: (t["metrics"]["log_loss"], t["metrics"]["brier"], -t["metrics"]["macro_f1"]))
    win_cid = best["candidate_id"]
    win_cal_m = best["calibration_method"]
    win_cfg = next(c for c in candidates if c.candidate_id == win_cid)
    win_pipe = models[win_cid]
    win_cal = cals[(win_cid, win_cal_m)]

    bundle_dir = Path("artifacts/ml_vi_v1/m1_vi_selected")
    export_bundle(
        bundle_dir=bundle_dir,
        pipeline=win_pipe,
        calibrator=win_cal,
        model_version=f"eng01-m1-vi-{win_cid}-v1",
        calibration_version=f"eng01-cal-vi-{win_cal_m}-v1",
        data_manifest_id=vi_manifest["data_manifest_id"],
        split_manifest_id=vi_manifest["split_manifest_id"],
        calibration_fit_split="calibration",
        reference_samples=val_rows,
        candidate_config=vars(win_cfg),
        environment_info={
            "python_version": platform.python_version(),
            "sklearn_version": sklearn.__version__,
            "numpy_version": np.__version__,
            "execution_mode": "LOCAL_VI_EXPERIMENT",
        },
    )

    loaded = LoadedMlBundle.load(bundle_dir, prefer_portable=True)
    assert loaded.portable_runtime is not None and loaded.load_warnings == ()

    test_probs = np.array([loaded.score_text(t) for t in x_test], dtype=np.float64)
    test_overall = evaluate_predictions(y_test, test_probs, threshold=0.50)
    test_ci = grouped_bootstrap_ci(y_test, test_probs, [r["component_id"] for r in test_rows], n_resamples=300)

    by_slice = {}
    for sname in sorted({r["slice_name"] for r in test_rows}):
        idxs = [i for i, r in enumerate(test_rows) if r["slice_name"] == sname]
        by_slice[sname] = evaluate_predictions(y_test[idxs], test_probs[idxs], threshold=0.50)

    # Latency measurement
    for t in x_test[:10]:
        _ = loaded.score_text(t)
    lat = []
    tracemalloc.start()
    for t in x_test:
        t0 = time.perf_counter()
        _ = loaded.score_text(t)
        lat.append((time.perf_counter() - t0) * 1000.0)
    tracemalloc.stop()
    p95_ms = float(np.percentile(lat, 95))

    c = policy["criteria"]
    checks = {
        "fpr_at_warning_0_58": {"actual": test_overall["operating_points"]["warning_0_58"]["fpr"], "limit": c["max_fpr_at_warning_0_58"], "pass": test_overall["operating_points"]["warning_0_58"]["fpr"] <= c["max_fpr_at_warning_0_58"]},
        "fpr_at_high_0_80": {"actual": test_overall["operating_points"]["high_0_80"]["fpr"], "limit": c["max_fpr_at_high_0_80"], "pass": test_overall["operating_points"]["high_0_80"]["fpr"] <= c["max_fpr_at_high_0_80"]},
        "recall_at_warning_0_58": {"actual": test_overall["operating_points"]["warning_0_58"]["recall"], "limit": c["min_recall_at_warning_0_58"], "pass": test_overall["operating_points"]["warning_0_58"]["recall"] >= c["min_recall_at_warning_0_58"]},
        "coverage_outside_0_42_0_58": {"actual": test_overall["coverage"], "limit": c["min_coverage_outside_0_42_0_58"], "pass": test_overall["coverage"] >= c["min_coverage_outside_0_42_0_58"]},
        "ece_10": {"actual": test_overall["ece_10"], "limit": c["max_ece_10"], "pass": test_overall["ece_10"] <= c["max_ece_10"]},
        "cpu_p95_ms": {"actual": p95_ms, "limit": c["max_cpu_p95_ms"], "pass": p95_ms <= c["max_cpu_p95_ms"]},
    }

    report = {
        "selected": {"candidate_id": win_cid, "calibration_method": win_cal_m},
        "data_counts": {k: v["rows"] for k, v in vi_manifest["partitions"].items()},
        "test_overall": {k: test_overall[k] for k in ("support", "macro_f1", "pr_auc", "fpr", "brier", "log_loss", "ece_10", "coverage", "selective_risk_error")},
        "test_ci95": test_ci,
        "by_slice": {k: {m: v[m] for m in ("support", "macro_f1", "fpr", "brier", "coverage")} for k, v in by_slice.items()},
        "approved_policy_checks": checks,
    }
    out_path = Path("reports/local/ml-kaggle-v1/m1_vi_eval_results.json")
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
