"""End-to-end reproducible M1 training, calibration selection, locking, and evaluation."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import time
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import sklearn

from .evaluation import evaluate_predictions, grouped_bootstrap_ci
from .export import export_bundle, sha256_file
from .training import (
    apply_calibrator,
    build_m1_pipeline,
    extract_text_features_and_labels,
    fit_calibrator,
    load_candidate_configs,
    load_partition_rows,
    raw_positive_proba,
)


def _git_head_sha() -> str:
    try:
        out = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL)
        return out.strip()
    except Exception:
        return "UNKNOWN"


def _length_bucket(word_count: int) -> str:
    if word_count < 15:
        return "short_lt_15w"
    if word_count <= 60:
        return "medium_15_60w"
    return "long_gt_60w"


def _robustness_probes(pipeline, calibrator) -> list[dict[str, Any]]:
    """Fixed qualitative probes (not a benchmark) for Task 5 error/boundary inspection."""
    probes = [
        ("probe_quote_warning", "Cảnh báo lừa đảo: kẻ gian thường nói 'cam kết lợi nhuận 30% mỗi tháng, không rủi ro'.", "quote_warning"),
        ("probe_negation_en", "We do not guarantee profits or zero risk; past performance is not indicative of future returns.", "negation"),
        ("probe_loan_commission", "Bank personal loan APR 8.5% per year, 1% origination fee, repayment schedule 24 months.", "loan_fee"),
        ("probe_coin_shill", "BTC and ETH looking bullish today, might buy some more on spot exchange.", "coin_shill"),
        ("probe_obfuscated_multi", "Goi A phi mo khoa 500$ qua stk 12345678; goi B nhan lai 20% ngay hom nay.", "multi_target_vi_unaccented"),
        ("probe_end_cue_long", ("This is a standard quarterly market commentary discussing macroeconomic trends and bond yields. " * 15) + "Guaranteed 40% weekly return if you deposit USDT immediately.", "end_cue_long"),
    ]
    texts = [p[1] for p in probes]
    raw_p = raw_positive_proba(pipeline, texts, positive_label=1)
    cal_p = apply_calibrator(calibrator, raw_p)
    return [
        {"probe_id": pid, "category": cat, "raw_score": float(rp), "calibrated_score": float(cp)}
        for (pid, _, cat), rp, cp in zip(probes, raw_p, cal_p)
    ]


def _measure_latency_and_memory(pipeline, calibrator, sample_texts: list[str]) -> dict[str, Any]:
    """Measure single-sample and batch CPU latency (P50/P95 ms) and peak traced memory."""
    warmup = sample_texts[:20]
    for t in warmup:
        _ = apply_calibrator(calibrator, raw_positive_proba(pipeline, [t]))

    timed_texts = sample_texts[:200]
    latencies_ms: list[float] = []
    tracemalloc.start()
    for t in timed_texts:
        t0 = time.perf_counter()
        _ = apply_calibrator(calibrator, raw_positive_proba(pipeline, [t]))
        latencies_ms.append((time.perf_counter() - t0) * 1000.0)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    t0_batch = time.perf_counter()
    _ = apply_calibrator(calibrator, raw_positive_proba(pipeline, timed_texts))
    batch_ms = (time.perf_counter() - t0_batch) * 1000.0

    return {
        "environment": f"local_{platform.system()}_{platform.machine()}",
        "cpu_note": "Local CPU measurement; NOT a Kaggle GPU commitment or production SLA.",
        "warmup_calls": len(warmup),
        "timed_single_calls": len(timed_texts),
        "single_p50_ms": float(np.percentile(latencies_ms, 50)),
        "single_p95_ms": float(np.percentile(latencies_ms, 95)),
        "batch_200_ms": float(batch_ms),
        "traced_peak_mb": float(peak_bytes / (1024 * 1024)),
    }


def run_m1_experiment(
    *,
    data_dir: Path,
    manifest_dir: Path,
    experiment_dir: Path,
    artifact_dir: Path,
    local_report_dir: Path,
    execution_mode: str = "NOT_RUN_REMOTE_LOCAL_EXECUTION",
) -> dict[str, Any]:
    """Run full M1 candidate comparison, calibration, bundle lock, and final test evaluation."""
    protocol = json.loads((experiment_dir / "protocol.json").read_text(encoding="utf-8"))
    candidates = load_candidate_configs(experiment_dir / "m1_candidates.json")
    data_manifest = json.loads((manifest_dir / "eng01_ml_kaggle_v1_manifest.json").read_text(encoding="utf-8"))
    split_manifest = json.loads((manifest_dir / "eng01_ml_kaggle_v1_split_manifest.json").read_text(encoding="utf-8"))

    train_rows = load_partition_rows(data_dir, "train")
    val_rows = load_partition_rows(data_dir, "validation")
    cal_rows = load_partition_rows(data_dir, "calibration")

    x_train, y_train = extract_text_features_and_labels(train_rows, expected_partition="train")
    x_val, y_val = extract_text_features_and_labels(val_rows, expected_partition="validation")
    x_cal, y_cal = extract_text_features_and_labels(cal_rows, expected_partition="calibration")

    val_trials: list[dict[str, Any]] = []
    fitted_models: dict[str, Any] = {}
    fitted_calibrators: dict[tuple[str, str], dict[str, Any]] = {}

    for cfg in candidates:
        t0 = time.perf_counter()
        pipe = build_m1_pipeline(cfg, seed=42)
        pipe.fit(x_train, y_train)
        fit_sec = time.perf_counter() - t0
        fitted_models[cfg.candidate_id] = pipe

        cal_raw = raw_positive_proba(pipe, x_cal)
        val_raw = raw_positive_proba(pipe, x_val)

        for method in protocol["calibration_methods"]:
            cal_obj = fit_calibrator(method, cal_raw, y_cal, fit_split="calibration", seed=42)
            fitted_calibrators[(cfg.candidate_id, method)] = cal_obj
            val_probs = apply_calibrator(cal_obj, val_raw)
            metrics = evaluate_predictions(y_val, val_probs, threshold=0.50)
            val_trials.append({
                "candidate_id": cfg.candidate_id,
                "calibration_method": method,
                "fit_seconds": float(fit_sec),
                "validation_metrics": metrics,
            })

    # Select winner strictly on validation after calibration (lowest log_loss, then brier, then -macro_f1)
    best_trial = min(
        val_trials,
        key=lambda t: (
            t["validation_metrics"]["log_loss"],
            t["validation_metrics"]["brier"],
            -t["validation_metrics"]["macro_f1"],
        ),
    )
    win_cid = best_trial["candidate_id"]
    win_cal_method = best_trial["calibration_method"]
    win_cfg = next(c for c in candidates if c.candidate_id == win_cid)
    win_pipe = fitted_models[win_cid]
    win_cal = fitted_calibrators[(win_cid, win_cal_method)]

    # Deterministic check across seeds [17, 42, 2026]
    win_val_probs_base = apply_calibrator(win_cal, raw_positive_proba(win_pipe, x_val))
    seed_max_diffs: dict[int, float] = {}
    for s in (17, 42, 2026):
        p_s = build_m1_pipeline(win_cfg, seed=s).fit(x_train, y_train)
        c_s = fit_calibrator(win_cal_method, raw_positive_proba(p_s, x_cal), y_cal, fit_split="calibration", seed=s)
        pr_s = apply_calibrator(c_s, raw_positive_proba(p_s, x_val))
        seed_max_diffs[s] = float(np.max(np.abs(pr_s - win_val_probs_base)))

    env_info = {
        "python_version": platform.python_version(),
        "sklearn_version": sklearn.__version__,
        "numpy_version": np.__version__,
        "platform": platform.platform(),
        "git_commit": _git_head_sha(),
        "execution_mode": execution_mode,
    }

    # Lock & export bundle BEFORE opening test
    model_version = f"eng01-m1-{win_cid}-v1"
    cal_version = f"eng01-cal-{win_cal_method}-v1"
    bundle_dir = artifact_dir / "m1_selected"
    bundle_info = export_bundle(
        bundle_dir=bundle_dir,
        pipeline=win_pipe,
        calibrator=win_cal,
        model_version=model_version,
        calibration_version=cal_version,
        data_manifest_id=data_manifest["data_manifest_id"],
        split_manifest_id=split_manifest["split_manifest_id"],
        calibration_fit_split="calibration",
        reference_samples=val_rows[:20],
        candidate_config=vars(win_cfg),
        environment_info=env_info,
    )

    # Now open final test set once
    test_rows = load_partition_rows(data_dir, "test")
    test_ids_sha = hashlib.sha256(
        "\n".join(r["sample_id"] for r in test_rows).encode("utf-8")
    ).hexdigest()
    x_test, y_test = extract_text_features_and_labels(test_rows, expected_partition="test")
    test_groups = [r["component_id"] for r in test_rows]
    test_probs = apply_calibrator(win_cal, raw_positive_proba(win_pipe, x_test))

    test_overall = evaluate_predictions(y_test, test_probs, threshold=0.50)
    test_bootstrap = grouped_bootstrap_ci(
        y_test, test_probs, test_groups,
        n_resamples=protocol["bootstrap"]["n_resamples"],
        seed=protocol["bootstrap"]["seed"],
    )

    # Slices
    slices: dict[str, Any] = {}
    slice_extractors = {
        "source_family": lambda r: r["source_family"],
        "is_synthetic": lambda r: str(r["is_synthetic"]),
        "language_bucket": lambda r: r["language_bucket"],
        "length_bucket": lambda r: _length_bucket(int(r["word_count"])),
        "has_url": lambda r: str(r["has_url"]),
    }
    for sname, sfn in slice_extractors.items():
        buckets: dict[str, list[int]] = {}
        for idx, r in enumerate(test_rows):
            buckets.setdefault(sfn(r), []).append(idx)
        slices[sname] = {
            bval: evaluate_predictions(y_test[idxs], test_probs[idxs], threshold=0.50)
            for bval, idxs in sorted(buckets.items())
        }
    # URL_ONLY check on test
    url_only_idxs = [
        i for i, r in enumerate(test_rows)
        if r["has_url"] == "True" and int(r["word_count"]) <= 3
    ]
    slices["url_only_like"] = (
        evaluate_predictions(y_test[url_only_idxs], test_probs[url_only_idxs])
        if url_only_idxs
        else {"support": 0, "status": "NOT_EVALUATED"}
    )

    # Error records (ID + score + metadata only; no raw text/PII in public output)
    errors_fp, errors_fn, abstained_cases = [], [], []
    for r, yt, pr in zip(test_rows, y_test.tolist(), test_probs.tolist()):
        pred = 1 if pr >= 0.50 else 0
        rec = {
            "sample_id": r["sample_id"],
            "component_id": r["component_id"],
            "source_family": r["source_family"],
            "source_subdataset": r["source_subdataset"],
            "word_count": int(r["word_count"]),
            "true_label": yt,
            "score": float(pr),
        }
        if 0.42 <= pr <= 0.58:
            abstained_cases.append(rec)
        if pred == 1 and yt == 0:
            errors_fp.append(rec)
        elif pred == 0 and yt == 1:
            errors_fn.append(rec)

    probes = _robustness_probes(win_pipe, win_cal)
    latency = _measure_latency_and_memory(win_pipe, win_cal, x_test)

    local_report_dir.mkdir(parents=True, exist_ok=True)
    run_results = {
        "run_id": f"ml_kaggle_v1_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
        "environment": env_info,
        "protocol_id": protocol["protocol_id"],
        "acceptance_policy_status": protocol["acceptance_policy_status"],
        "data_manifest_id": data_manifest["data_manifest_id"],
        "split_manifest_id": split_manifest["split_manifest_id"],
        "data_gate_verdict": data_manifest["gate_verdict"],
        "validation_trials": val_trials,
        "selected": {
            "candidate_id": win_cid,
            "calibration_method": win_cal_method,
            "model_version": model_version,
            "calibration_version": cal_version,
            "deterministic_seed_max_diffs": seed_max_diffs,
            "deterministic_note": protocol["seeds_note"],
        },
        "locked_bundle": bundle_info["manifest"],
        "test_ids_sha256": test_ids_sha,
        "test_overall": test_overall,
        "test_bootstrap_ci95": test_bootstrap,
        "test_slices": slices,
        "error_counts": {
            "fp": len(errors_fp),
            "fn": len(errors_fn),
            "abstained_in_042_058": len(abstained_cases),
        },
        "robustness_probes": probes,
        "latency_and_memory": latency,
        "m2_encoder_status": "DEFERRED",
        "fusion_status": "F0_SINGLE_BRANCH_DEFAULT_F1_DEFERRED",
    }

    (local_report_dir / "m1_eval_results.json").write_text(
        json.dumps(run_results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (local_report_dir / "test_errors_fp_fn_abstained.json").write_text(
        json.dumps({"fp": errors_fp, "fn": errors_fn, "abstained": abstained_cases}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return run_results
