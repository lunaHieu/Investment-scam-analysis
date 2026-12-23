"""M1 TF-IDF + Logistic Regression training and independent calibration."""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

FEATURE_ALLOWLIST = ("text",)
FORBIDDEN_COLUMNS = frozenset({
    "sample_id", "component_id", "partition", "source_family",
    "source_subdataset", "label", "gate_path", "lexicon_score",
    "semantic_score", "investment_score", "agent_answer",
})


@dataclass(frozen=True)
class M1Config:
    candidate_id: str
    rationale: str
    word_ngram_range: tuple[int, int]
    word_max_features: int
    char_ngram_range: tuple[int, int]
    char_max_features: int
    min_df: int
    sublinear_tf: bool
    lr_c: float
    class_weight: str | None
    max_iter: int = 1000

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> M1Config:
        return cls(
            candidate_id=data["candidate_id"],
            rationale=data["rationale"],
            word_ngram_range=(int(data["word_ngram_range"][0]), int(data["word_ngram_range"][1])),
            word_max_features=int(data["word_max_features"]),
            char_ngram_range=(int(data["char_ngram_range"][0]), int(data["char_ngram_range"][1])),
            char_max_features=int(data["char_max_features"]),
            min_df=int(data["min_df"]),
            sublinear_tf=bool(data["sublinear_tf"]),
            lr_c=float(data["lr_c"]),
            class_weight=data.get("class_weight"),
            max_iter=int(data.get("max_iter", 1000)),
        )


def load_partition_rows(data_dir: Path, partition: str) -> list[dict[str, str]]:
    """Load a locked partition CSV and verify every row belongs to that partition."""
    path = data_dir / f"{partition}.csv"
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError(f"Empty partition: {partition}")
    bad = [r["sample_id"] for r in rows if r.get("partition") != partition]
    if bad:
        raise ValueError(f"Partition mismatch in {path}: {bad[:3]}")
    return rows


def extract_text_features_and_labels(
    rows: list[dict[str, str]],
    *,
    expected_partition: str,
) -> tuple[list[str], np.ndarray]:
    """Extract strictly allowlisted text input and binary labels for a single partition."""
    texts: list[str] = []
    labels: list[int] = []
    for row in rows:
        if row.get("partition") != expected_partition:
            raise ValueError(f"Fit-scope violation: expected {expected_partition}, got {row.get('partition')}")
        text = row["text"]
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"Empty text in {row.get('sample_id')}")
        lbl = int(row["label"])
        if lbl not in (0, 1):
            raise ValueError(f"Invalid binary label {lbl} in {row.get('sample_id')}")
        texts.append(text)
        labels.append(lbl)
    return texts, np.asarray(labels, dtype=np.int64)


def build_m1_pipeline(config: M1Config, *, seed: int = 42) -> Pipeline:
    """Build standard sklearn Pipeline (TF-IDF word+char -> LogisticRegression)."""
    features = FeatureUnion(
        transformer_list=[
            (
                "word_tfidf",
                TfidfVectorizer(
                    analyzer="word",
                    ngram_range=config.word_ngram_range,
                    max_features=config.word_max_features,
                    min_df=config.min_df,
                    sublinear_tf=config.sublinear_tf,
                    lowercase=True,
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=config.char_ngram_range,
                    max_features=config.char_max_features,
                    min_df=config.min_df,
                    sublinear_tf=config.sublinear_tf,
                    lowercase=True,
                ),
            ),
        ]
    )
    clf = LogisticRegression(
        C=config.lr_c,
        class_weight=config.class_weight,
        solver="lbfgs",
        max_iter=config.max_iter,
        random_state=seed,
    )
    return Pipeline([("features", features), ("clf", clf)])


def positive_class_index(classes: np.ndarray | list[int], positive_label: int = 1) -> int:
    """Locate the exact column index of the positive class without assuming index 1."""
    cls_list = list(classes)
    if positive_label not in cls_list:
        raise ValueError(f"Positive label {positive_label} missing from classes_={cls_list}")
    return cls_list.index(positive_label)


def raw_positive_proba(pipeline: Pipeline, texts: list[str], positive_label: int = 1) -> np.ndarray:
    clf = pipeline.named_steps["clf"]
    idx = positive_class_index(clf.classes_, positive_label=positive_label)
    probs = pipeline.predict_proba(texts)[:, idx]
    return np.asarray(probs, dtype=np.float64)


def _probs_to_logits(probs: np.ndarray) -> np.ndarray:
    clipped = np.clip(probs, 1e-6, 1.0 - 1e-6)
    return np.log(clipped / (1.0 - clipped))


def fit_calibrator(
    method: str,
    raw_probs: np.ndarray,
    labels: np.ndarray,
    *,
    fit_split: str = "calibration",
    seed: int = 42,
) -> dict[str, Any]:
    """Fit an independent post-hoc calibrator artifact using only the calibration split."""
    if fit_split != "calibration":
        raise ValueError(f"Calibrator must be fit on calibration split, got {fit_split}")
    if method == "raw":
        return {
            "method": "raw",
            "estimator": None,
            "positive_class_index": 1,
            "fit_split": fit_split,
        }
    if method == "sigmoid":
        logits = _probs_to_logits(raw_probs).reshape(-1, 1)
        lr = LogisticRegression(C=1e6, solver="lbfgs", max_iter=1000, random_state=seed)
        lr.fit(logits, labels)
        pos_idx = positive_class_index(lr.classes_, positive_label=1)
        return {
            "method": "sigmoid",
            "estimator": lr,
            "positive_class_index": pos_idx,
            "fit_split": fit_split,
        }
    if method == "isotonic":
        iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")
        iso.fit(raw_probs, labels)
        return {
            "method": "isotonic",
            "estimator": iso,
            "positive_class_index": None,
            "fit_split": fit_split,
        }
    raise ValueError(f"Unsupported calibration method: {method}")


def apply_calibrator(calibrator: dict[str, Any], raw_probs: np.ndarray) -> np.ndarray:
    """Apply a serialized calibrator dict to raw positive probabilities."""
    method = calibrator["method"]
    if method == "raw":
        out = np.asarray(raw_probs, dtype=np.float64)
    elif method == "sigmoid":
        logits = _probs_to_logits(np.asarray(raw_probs, dtype=np.float64)).reshape(-1, 1)
        pos_idx = int(calibrator["positive_class_index"])
        out = calibrator["estimator"].predict_proba(logits)[:, pos_idx]
    elif method == "isotonic":
        out = calibrator["estimator"].predict(np.asarray(raw_probs, dtype=np.float64))
    else:
        raise ValueError(f"Unknown calibrator method: {method}")
    return np.clip(np.asarray(out, dtype=np.float64), 0.0, 1.0)


def load_candidate_configs(path: Path) -> list[M1Config]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if len(raw) > 6:
        raise ValueError(f"Protocol caps M1 candidates at 6, got {len(raw)}")
    return [M1Config.from_dict(item) for item in raw]
