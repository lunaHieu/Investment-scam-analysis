"""Train, export portable bundle, and evaluate M1-VI v3 on clean 2-human gold sets."""
from __future__ import annotations

import csv
import json
import platform
import time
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


def _eval_gold_csv(loaded: LoadedMlBundle, csv_path: Path) -> dict[str, Any]:
    with csv_path.open("r", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r.get("label", "").strip() in ("0", "1")]
    texts = [r["text"] for r in rows]
    labels = np.array([int(r["label"].strip()) for r in rows], dtype=np.int64)
    probs = np.array([loaded.score_text(t) for t in texts], dtype=np.float64)
    metrics = evaluate_predictions(labels, probs, threshold=0.50)
    pos = int((labels == 1).sum())
    neg = int((labels == 0).sum())
    return {
        "support": int(len(labels)),
        "pos_support": pos,
        "neg_support": neg,
        "macro_f1": metrics["macro_f1"],
        "pr_auc": metrics["pr_auc"],
        "fpr": metrics["fpr"],
        "brier": metrics["brier"],
        "ece_10": metrics["ece_10"],
        "coverage": metrics["coverage"],
        "recall_at_0_58": float(((probs >= 0.58) & (labels == 1)).sum() / pos) if pos else 0.0,
        "fpr_at_0_58": float(((probs >= 0.58) & (labels == 0)).sum() / neg) if neg else 0.0,
        "fpr_at_0_80": float(((probs >= 0.80) & (labels == 0)).sum() / neg) if neg else 0.0,
    }


def main() -> None:
    data_dir = Path("data/processed/eng01_vi_experiment_v3")
    manifest_dir = Path("data/manifests")
    vi_manifest = json.loads((manifest_dir / "eng01_vi_experiment_v3_manifest.json").read_text(encoding="utf-8"))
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

    bundle_dir = Path("artifacts/ml_vi_v3/m1_vi_v3_selected")
    export_bundle(
        bundle_dir=bundle_dir,
        pipeline=win_pipe,
        calibrator=win_cal,
        model_version=f"eng01-m1-vi-v3-{win_cid}",
        calibration_version=f"eng01-cal-vi-v3-{win_cal_m}",
        data_manifest_id=vi_manifest["data_manifest_id"],
        split_manifest_id=vi_manifest["split_manifest_id"],
        calibration_fit_split="calibration",
        reference_samples=val_rows[:20],
        candidate_config=vars(win_cfg),
        environment_info={
            "python_version": platform.python_version(),
            "sklearn_version": sklearn.__version__,
            "numpy_version": np.__version__,
            "execution_mode": "LOCAL_VI_V3_PORTABLE_RUNTIME",
        },
    )

    loaded = LoadedMlBundle.load(bundle_dir, prefer_portable=True)
    assert loaded.portable_runtime is not None and loaded.load_warnings == ()

    test_probs = np.array([loaded.score_text(t) for t in x_test], dtype=np.float64)
    test_overall = evaluate_predictions(y_test, test_probs, threshold=0.50)
    test_ci = grouped_bootstrap_ci(y_test, test_probs, [r["component_id"] for r in test_rows], n_resamples=300)

    for t in x_test[:10]:
        _ = loaded.score_text(t)
    lat = []
    for t in x_test:
        t0 = time.perf_counter()
        _ = loaded.score_text(t)
        lat.append((time.perf_counter() - t0) * 1000.0)
    p95_ms = float(np.percentile(lat, 95))

    gold_dir = Path("data/processed/eng01_vi_gold_v1")
    gold_eval = {}
    for gname in ("t_166_gold", "adv_48_gold"):
        gp = gold_dir / f"{gname}.csv"
        if gp.exists():
            gold_eval[gname] = _eval_gold_csv(loaded, gp)

    report = {
        "selected": {"candidate_id": win_cid, "calibration_method": win_cal_m},
        "bundle_dir": bundle_dir.as_posix(),
        "cpu_p95_ms": p95_ms,
        "max_cpu_p95_ms": policy["criteria"]["max_cpu_p95_ms"],
        "test_overall": {k: test_overall[k] for k in ("support", "pos_support", "neg_support", "macro_f1", "pr_auc", "fpr", "brier", "log_loss", "ece_10", "coverage", "operating_points")},
        "test_ci95": test_ci,
        "gold_eval": gold_eval,
    }
    Path("reports/local/ml-kaggle-v1/m1_vi_v3_eval_results.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "selected": report["selected"],
        "bundle_dir": report["bundle_dir"],
        "cpu_p95_ms": round(p95_ms, 3),
        "gold_eval": gold_eval,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
