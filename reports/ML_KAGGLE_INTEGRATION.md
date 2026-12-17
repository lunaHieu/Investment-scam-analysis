# ENG01 ML Kaggle v1 — Integration & Contract Verification Report

## 1. Contract Mapping (Existing Interfaces Preserved)
| Surface | Contract / Port | Implementation | Behavior & Invariants |
| --- | --- | --- | --- |
| `AnalysisService` | `CalibratedInference` (`application/ports.py`) | `SklearnCalibratedInference` (`infrastructure/ml_inference.py`) | Exposes `ModelManifest`; scores `NormalizedInput.text_context.normalized_text` for `TEXT` and `TEXT_URL` (text-only); rejects `URL_ONLY` (`UnsupportedProfileError`). |
| `CoreSession` | `MlPort` (`application/core_routing.py`) | `CoreTargetMlPort` (`infrastructure/ml_inference.py`) | `check_input(target, snapshot_hash)` requires explicit `(target_id, snapshot_hash)` text snapshot; never uses `target_id`, `reported_answers`, or cross-target text merging. |
| Bundle Loader | `LoadedMlBundle` | `infrastructure/ml_inference.py` | Verifies `ModelManifest`, `model_sha256`, `calibrator_sha256`, `fit_split`, `calibration_method`, `classes_` / `positive_class_index`, finite `[0, 1]` bounds, and timeout. Zero import of `eng01.mlops`. |

## 2. Offline Verification Results
- **Parity (Local & Kaggle Output):**
  - Local bundle: `SklearnCalibratedInference` and `LoadedMlBundle.score_text` match `artifacts/ml_kaggle_v1/m1_selected/reference_io.json` within `< 1e-9`.
  - Kaggle private output (`scriptVersionId=384080124`, `model_sha256=c7ad30a4141c2dc94174aa45edf4648dd50dde43312b92f665bee3a125369340`): downloaded `results.zip`, verified SHA-256 and loaded in backend `.venv` (`scikit-learn 1.10.0`); `max_abs_diff = 0.0` across all 20 `reference_io.json` samples, and test `macro_f1 = 0.7837759854993184` matches local run.
  - **Real Compatibility Warning Observed:** Unpickling Kaggle's `scikit-learn 1.6.1` artifacts on backend `scikit-learn 1.10.0` emits `InconsistentVersionWarning` (8 warnings for `TfidfTransformer`, `TfidfVectorizer`, `FeatureUnion`, `LogisticRegression`, `Pipeline`). Pinning/aligning `scikit-learn` between training and inference environments is required before any release candidate.
- **Tampering & Error Handling (`tests/test_ml_core_integration.py`):** Verified rejection of tampered `model_sha256`, tampered `calibrator_sha256`, missing files, `fit_split` mismatch, inverted `classes_`, NaN/Inf/out-of-range probabilities, `URL_ONLY` profile, timeout (`TIMEOUT` / `AnalysisUnavailableError`), and missing text snapshot (`MISSING_TEXT_SNAPSHOT`).
- **CORE Offline Routing Harness:**
  - `MEDIUM` + `ml_enabled=False`: `NOT_RUN` / `DISABLED_BY_CONFIG`, 0 ML calls, routed to Agent.
  - `MEDIUM` + `ml_enabled=True` + real `CoreTargetMlPort` + `fusion_config_present=False`: `ml_status="VALID"`, stops at `UNAVAILABLE` / `FUSION_NOT_CONFIGURED` (`BLOCKED_FUSION_POLICY`).
  - `HIGH` (C01): skips ML (`HIGH_ROUTE`), routed to Agent.
  - `LOW` (complete, no unresolved signals): `LOW_EARLY_EXIT`, 0 ML calls.
- **Bootstrap / Production Config:** `src/eng01/bootstrap.py` and default `RoutingConfig` remain unchanged; ML is NOT enabled in production.

## 3. Offline Trial & Rollback Instructions
1. To test offline with `AnalysisService`: load `bundle = LoadedMlBundle.load(Path("artifacts/ml_kaggle_v1/m1_selected"))` and pass `SklearnCalibratedInference(bundle)` to `AnalysisService`.
2. To rollback: omit `inference` / `ml_port` or set `RoutingConfig(ml_enabled=False)`.
