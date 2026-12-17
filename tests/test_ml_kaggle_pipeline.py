"""Tests for split isolation, fit-scope, positive-class mapping, and metric edge cases."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer

from eng01.mlops import (
    M1Config,
    apply_calibrator,
    build_m1_pipeline,
    evaluate_predictions,
    extract_text_features_and_labels,
    fit_calibrator,
    positive_class_index,
    raw_positive_proba,
)

DATA_DIR = Path("data/processed/eng01_ml_kaggle_v1")
SPLIT_MANIFEST = Path("data/manifests/eng01_ml_kaggle_v1_split_manifest.json")


def test_split_manifest_has_zero_cross_partition_overlaps():
    manifest = json.loads(SPLIT_MANIFEST.read_text(encoding="utf-8"))
    overlaps = manifest["cross_partition_overlaps"]
    assert overlaps["sample_id"] == 0
    assert overlaps["component_id"] == 0
    assert overlaps["normalized_text_sha256"] == 0
    assert overlaps["near_dup_085_pairs"] == 0
    assert overlaps["v6_test_538_overlap"] == 0


@pytest.mark.skipif(not DATA_DIR.exists(), reason="Local processed dataset not generated")
def test_processed_partitions_are_disjoint_on_disk():
    parts = {}
    for name in ("train", "validation", "calibration", "test"):
        with (DATA_DIR / f"{name}.csv").open(encoding="utf-8", newline="") as f:
            parts[name] = list(csv.DictReader(f))
            assert all(r["partition"] == name for r in parts[name])
    names = list(parts.keys())
    for i, p1 in enumerate(names):
        for p2 in names[i + 1 :]:
            ids1 = {r["sample_id"] for r in parts[p1]}
            ids2 = {r["sample_id"] for r in parts[p2]}
            cmp1 = {r["component_id"] for r in parts[p1]}
            cmp2 = {r["component_id"] for r in parts[p2]}
            h1 = {r["normalized_text_sha256"] for r in parts[p1]}
            h2 = {r["normalized_text_sha256"] for r in parts[p2]}
            assert not (ids1 & ids2)
            assert not (cmp1 & cmp2)
            assert not (h1 & h2)


def test_fit_scope_rejects_cross_partition_and_only_learns_train_vocab():
    train_rows = [
        {"sample_id": "1", "partition": "train", "text": "guaranteed profit deposit now", "label": "1", "source_family": "s1"},
        {"sample_id": "2", "partition": "train", "text": "guaranteed profit deposit fast", "label": "1", "source_family": "s1"},
        {"sample_id": "3", "partition": "train", "text": "quarterly earnings report stable", "label": "0", "source_family": "s2"},
        {"sample_id": "4", "partition": "train", "text": "quarterly earnings report filed", "label": "0", "source_family": "s2"},
    ]
    val_rows = [
        {"sample_id": "5", "partition": "validation", "text": "zzvalonlytokenzz guaranteed", "label": "1"},
    ]
    with pytest.raises(ValueError, match="Fit-scope violation"):
        extract_text_features_and_labels(val_rows, expected_partition="train")

    texts, y = extract_text_features_and_labels(train_rows, expected_partition="train")
    cfg = M1Config("test", "test", (1, 1), 100, (3, 3), 100, min_df=1, sublinear_tf=True, lr_c=1.0, class_weight="balanced")
    pipe = build_m1_pipeline(cfg, seed=42)
    pipe.fit(texts, y)

    word_vocab = pipe.named_steps["features"].named_transformers["word_tfidf"].vocabulary_
    assert "zzvalonlytokenzz" not in word_vocab
    assert "zztestonlytokenzz" not in word_vocab
    assert "s1" not in word_vocab


def test_positive_class_index_handles_inverted_classes():
    from sklearn.base import BaseEstimator

    class _InvertedClf(BaseEstimator):
        def fit(self, X, y=None):
            self.classes_ = np.array([1, 0])
            return self

        def predict_proba(self, X):
            # Column 0 is class 1 (prob 0.85), column 1 is class 0 (prob 0.15)
            return np.array([[0.85, 0.15] for _ in range(X.shape[0])])

    pipe = Pipeline([("features", TfidfVectorizer()), ("clf", _InvertedClf())]).fit(["sample text", "other text"], [1, 0])
    assert positive_class_index(pipe.named_steps["clf"].classes_, positive_label=1) == 0
    probs = raw_positive_proba(pipe, ["sample text"], positive_label=1)
    assert probs.tolist() == pytest.approx([0.85])


def test_calibrator_requires_calibration_split_and_single_class_metrics_are_undefined():
    with pytest.raises(ValueError, match="calibration split"):
        fit_calibrator("sigmoid", np.array([0.2, 0.8]), np.array([0, 1]), fit_split="test")

    res = evaluate_predictions(np.array([1, 1, 1]), np.array([0.9, 0.8, 0.7]))
    assert res["macro_f1"] == "UNDEFINED"
    assert res["pr_auc"] == "UNDEFINED"
    assert res["fpr"] == "UNDEFINED"
