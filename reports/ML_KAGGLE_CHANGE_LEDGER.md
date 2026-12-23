# ENG01 ML Kaggle v1 — Change Ledger

| File | Symbol / Scope | Purpose |
| --- | --- | --- |
| `src/eng01/mlops/dataset.py` | `build_eng01_ml_kaggle_v1`, `load_verified_sources`, `find_near_duplicate_pairs` | Pre-train data quality gate, quarantine accounting, dedup, group graph, locked 4-way split |
| `src/eng01/mlops/training.py` | `M1Config`, `build_m1_pipeline`, `fit_calibrator`, `apply_calibrator`, `positive_class_index` | M1 TF-IDF + LR training, fit-scope enforcement, independent calibration |
| `src/eng01/mlops/evaluation.py` | `evaluate_predictions`, `compute_ece`, `grouped_bootstrap_ci` | Classification, calibration, abstention, slice, and grouped bootstrap metrics |
| `src/eng01/mlops/export.py` | `export_bundle`, `sha256_file` | Hash-verified bundle export with `ModelManifest` and `reference_io.json` |
| `src/eng01/mlops/runner.py` | `run_m1_experiment` | End-to-end M1 validation selection, bundle lock, test evaluation, probes, latency |
| `src/eng01/mlops/__init__.py` | public exports | Facade for `eng01.mlops` |
| `src/eng01/infrastructure/ml_inference.py` | `LoadedMlBundle`, `SklearnCalibratedInference`, `CoreTargetMlPort` | Runtime/offline loader and adapters for `CalibratedInference` and `MlPort` |
| `scripts/prepare_ml_kaggle_v1.py` | `main` | Thin CLI to build `eng01_ml_kaggle_v1` and manifests |
| `scripts/train_ml_kaggle_v1.py` | `main` | Thin CLI to run M1 experiment |
| `experiments/ml_kaggle_v1/protocol.json` | protocol config | Locked evaluation, calibration, and bootstrap protocol |
| `experiments/ml_kaggle_v1/m1_candidates.json` | 6 candidate configs | Locked M1 candidate shortlist |
| `data/manifests/eng01_ml_kaggle_v1_manifest.json` | data manifest | Verified provenance, quarantine counts, `EXPERIMENT_ONLY` verdict |
| `data/manifests/eng01_ml_kaggle_v1_split_manifest.json` | split manifest | Partition hashes and zero-overlap assertions |
| `notebooks/ENG01_ML_Kaggle.ipynb` | Kaggle notebook | Thin wrapper calling `eng01.mlops.runner.run_m1_experiment` |
| `tests/test_ml_kaggle_pipeline.py` | 5 unit tests | Split isolation, fit-scope, inverted `classes_`, calibration split & undefined class checks |
| `tests/test_ml_core_integration.py` | 4 integration tests | Real bundle parity, tampering/error checks, offline `CoreSession` routing harness |
| `reports/ML_KAGGLE_*.md` | 4 reports | Data acceptance, results, integration, and change ledger |
