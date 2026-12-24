"""OOF logistic meta-model Fusion F1 vs single-branch F0 evaluator (ADR-004)."""
from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.linear_model import LogisticRegression

from .evaluation import evaluate_predictions
from .training import positive_class_index


def _to_logits(probs: np.ndarray) -> np.ndarray:
    clipped = np.clip(np.asarray(probs, dtype=np.float64), 1e-6, 1.0 - 1e-6)
    return np.log(clipped / (1.0 - clipped))


def fit_and_compare_fusion_f1(
    *,
    oof_branch_probs: dict[str, np.ndarray],
    oof_labels: np.ndarray,
    val_branch_probs: dict[str, np.ndarray],
    val_labels: np.ndarray,
    is_oof: bool = True,
    seed: int = 42,
) -> dict[str, Any]:
    """Fit logistic meta-model F1 on strictly OOF branch probabilities and compare against F0."""
    if not is_oof:
        raise ValueError("ADR-004 forbids fitting Fusion F1 on in-sample predictions")
    branch_names = sorted(oof_branch_probs)
    if len(branch_names) < 2:
        raise ValueError("Fusion F1 requires at least 2 evaluated branches")
    if set(val_branch_probs) != set(branch_names):
        raise ValueError("OOF and validation branch names must match")

    x_oof = np.column_stack([_to_logits(oof_branch_probs[b]) for b in branch_names])
    x_val = np.column_stack([_to_logits(val_branch_probs[b]) for b in branch_names])

    meta = LogisticRegression(C=1.0, solver="lbfgs", max_iter=1000, random_state=seed)
    meta.fit(x_oof, oof_labels)
    pos_idx = positive_class_index(meta.classes_, positive_label=1)
    f1_val_probs = meta.predict_proba(x_val)[:, pos_idx]
    f1_metrics = evaluate_predictions(val_labels, f1_val_probs, threshold=0.50)

    # Compare against F0 (best single branch on validation log-loss)
    f0_candidates = {
        b: evaluate_predictions(val_labels, val_branch_probs[b], threshold=0.50)
        for b in branch_names
    }
    f0_best_name = min(f0_candidates, key=lambda b: f0_candidates[b]["log_loss"])
    f0_metrics = f0_candidates[f0_best_name]

    improves_ll = f1_metrics["log_loss"] < f0_metrics["log_loss"]
    improves_f1 = f1_metrics["macro_f1"] >= f0_metrics["macro_f1"]
    return {
        "branches": branch_names,
        "f0_best_branch": f0_best_name,
        "f0_metrics": {k: f0_metrics[k] for k in ("macro_f1", "pr_auc", "log_loss", "brier", "fpr")},
        "f1_metrics": {k: f1_metrics[k] for k in ("macro_f1", "pr_auc", "log_loss", "brier", "fpr")},
        "f1_beats_f0": bool(improves_ll and improves_f1),
        "coef": meta.coef_[0].tolist(),
        "intercept": float(meta.intercept_[0]),
    }
