"""Offline MLOps package for ENG01 (dataset gate, M1 training, evaluation, and bundle export)."""
from .dataset import build_eng01_ml_kaggle_v1, find_near_duplicate_pairs, normalize_text_key
from .evaluation import compute_ece, evaluate_predictions, grouped_bootstrap_ci
from .export import export_bundle, sha256_file
from .training import (
    M1Config,
    apply_calibrator,
    build_m1_pipeline,
    extract_text_features_and_labels,
    fit_calibrator,
    load_candidate_configs,
    load_partition_rows,
    positive_class_index,
    raw_positive_proba,
)

__all__ = [
    "M1Config",
    "apply_calibrator",
    "build_eng01_ml_kaggle_v1",
    "build_m1_pipeline",
    "compute_ece",
    "evaluate_predictions",
    "export_bundle",
    "extract_text_features_and_labels",
    "find_near_duplicate_pairs",
    "fit_calibrator",
    "grouped_bootstrap_ci",
    "load_candidate_configs",
    "load_partition_rows",
    "normalize_text_key",
    "positive_class_index",
    "raw_positive_proba",
    "sha256_file",
]
