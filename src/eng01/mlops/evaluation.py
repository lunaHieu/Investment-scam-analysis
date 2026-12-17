"""Evaluation metrics, calibration diagnostics, grouped bootstrap, slices, and latency."""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Any

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    log_loss,
    precision_recall_fscore_support,
)


def compute_ece(y_true: np.ndarray, probs: np.ndarray, n_bins: int = 10) -> tuple[float, list[dict[str, Any]]]:
    """Expected Calibration Error with fixed equal-width bins over [0, 1]."""
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    bins: list[dict[str, Any]] = []
    n = len(y_true)
    for i in range(n_bins):
        lo, hi = float(edges[i]), float(edges[i + 1])
        if i == n_bins - 1:
            mask = (probs >= lo) & (probs <= hi)
        else:
            mask = (probs >= lo) & (probs < hi)
        cnt = int(mask.sum())
        if cnt == 0:
            bins.append({"lo": lo, "hi": hi, "count": 0, "avg_pred": None, "emp_pos": None})
            continue
        avg_pred = float(probs[mask].mean())
        emp_pos = float(y_true[mask].mean())
        ece += (cnt / n) * abs(avg_pred - emp_pos)
        bins.append({"lo": lo, "hi": hi, "count": cnt, "avg_pred": avg_pred, "emp_pos": emp_pos})
    return float(ece), bins


def evaluate_predictions(
    y_true: np.ndarray,
    probs: np.ndarray,
    *,
    threshold: float = 0.50,
    safe_upper: float = 0.42,
    warning_lower: float = 0.58,
) -> dict[str, Any]:
    """Compute classification, calibration, and abstention metrics; return UNDEFINED when a class is absent."""
    n = int(len(y_true))
    if n == 0:
        return {"support": 0, "status": "NOT_EVALUATED"}

    pos_count = int((y_true == 1).sum())
    neg_count = int((y_true == 0).sum())
    both_classes = pos_count > 0 and neg_count > 0

    preds = (probs >= threshold).astype(np.int64)
    tn, fp, fn, tp = (int(x) for x in confusion_matrix(y_true, preds, labels=[0, 1]).ravel())

    prec, rec, f1, sup = precision_recall_fscore_support(
        y_true, preds, labels=[0, 1], zero_division=0.0
    )
    macro_f1: float | str = float((f1[0] + f1[1]) / 2.0) if both_classes else "UNDEFINED"
    fpr: float | str = float(fp / (fp + tn)) if (fp + tn) > 0 else "UNDEFINED"
    ap: float | str = float(average_precision_score(y_true, probs)) if both_classes else "UNDEFINED"
    ll: float | str = float(log_loss(y_true, np.clip(probs, 1e-15, 1.0 - 1e-15), labels=[0, 1]))
    brier = float(brier_score_loss(y_true, probs))
    ece, bins = compute_ece(y_true, probs, n_bins=10)

    # Abstention band [safe_upper, warning_lower] per eng01-policy-1.0
    decided_mask = (probs < safe_upper) | (probs > warning_lower)
    decided_count = int(decided_mask.sum())
    coverage = float(decided_count / n)
    if decided_count > 0:
        decided_preds = (probs[decided_mask] > warning_lower).astype(np.int64)
        selective_error = float((decided_preds != y_true[decided_mask]).mean())
    else:
        selective_error = "UNDEFINED"

    # Operating point at warning_lower (0.58) and high_risk_lower (0.80)
    op_metrics = {}
    for op_name, op_thr in [("t_0_50", 0.50), ("warning_0_58", 0.58), ("high_0_80", 0.80)]:
        op_preds = (probs >= op_thr).astype(np.int64)
        o_tn, o_fp, o_fn, o_tp = (int(x) for x in confusion_matrix(y_true, op_preds, labels=[0, 1]).ravel())
        op_metrics[op_name] = {
            "threshold": op_thr,
            "tp": o_tp, "fp": o_fp, "tn": o_tn, "fn": o_fn,
            "fpr": float(o_fp / (o_fp + o_tn)) if (o_fp + o_tn) > 0 else "UNDEFINED",
            "recall": float(o_tp / (o_tp + o_fn)) if (o_tp + o_fn) > 0 else "UNDEFINED",
            "precision": float(o_tp / (o_tp + o_fp)) if (o_tp + o_fp) > 0 else "UNDEFINED",
        }

    return {
        "support": n,
        "pos_support": pos_count,
        "neg_support": neg_count,
        "threshold": threshold,
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "class_0": {"precision": float(prec[0]), "recall": float(rec[0]), "f1": float(f1[0]), "support": int(sup[0])},
        "class_1": {"precision": float(prec[1]), "recall": float(rec[1]), "f1": float(f1[1]), "support": int(sup[1])},
        "macro_f1": macro_f1,
        "pr_auc": ap,
        "fpr": fpr,
        "brier": brier,
        "log_loss": ll,
        "ece_10": ece,
        "reliability_bins": bins,
        "abstention_band": [safe_upper, warning_lower],
        "decided_count": decided_count,
        "abstained_count": n - decided_count,
        "coverage": coverage,
        "selective_risk_error": selective_error,
        "operating_points": op_metrics,
    }


def grouped_bootstrap_ci(
    y_true: np.ndarray,
    probs: np.ndarray,
    groups: list[str],
    *,
    n_resamples: int = 500,
    seed: int = 20261217,
    threshold: float = 0.50,
) -> dict[str, Any]:
    """Component-grouped bootstrap 95% CI for macro_f1, pr_auc, brier, and fpr."""
    rng = np.random.default_rng(seed)
    group_to_idx: dict[str, list[int]] = defaultdict(list)
    for i, g in enumerate(groups):
        group_to_idx[g].append(i)
    unique_groups = sorted(group_to_idx)
    g_count = len(unique_groups)
    g_arrays = [np.asarray(group_to_idx[g], dtype=np.int64) for g in unique_groups]

    vals: dict[str, list[float]] = {"macro_f1": [], "pr_auc": [], "brier": [], "fpr": []}
    skipped_single_class = 0
    for _ in range(n_resamples):
        chosen = rng.integers(0, g_count, size=g_count)
        idx = np.concatenate([g_arrays[c] for c in chosen])
        yt = y_true[idx]
        pr = probs[idx]
        if len(np.unique(yt)) < 2:
            skipped_single_class += 1
            continue
        res = evaluate_predictions(yt, pr, threshold=threshold)
        for k in vals:
            v = res[k]
            if isinstance(v, float) and math.isfinite(v):
                vals[k].append(v)

    cis: dict[str, Any] = {
        "n_resamples": n_resamples,
        "n_groups": g_count,
        "seed": seed,
        "skipped_single_class_draws": skipped_single_class,
    }
    for k, arr in vals.items():
        if len(arr) >= 10:
            lo, hi = np.percentile(arr, [2.5, 97.5])
            cis[k] = {"mean": float(np.mean(arr)), "ci95": [float(lo), float(hi)]}
        else:
            cis[k] = "UNDEFINED"
    return cis
