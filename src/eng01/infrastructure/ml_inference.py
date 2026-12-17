"""Offline/runtime artifact loader and inference adapters for CalibratedInference and MlPort.

Strictly independent of eng01.mlops; verifies SHA-256, label mapping, calibrator pairing,
profile support, and output bounds before returning any probability.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
import warnings
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import sklearn

from eng01.application import MlInputCheck, MlOutput, MlPort
from eng01.application.ports import AnalysisUnavailableError, CalibratedInference, UnsupportedProfileError
from eng01.contracts import ModelManifest
from eng01.domain import CoreTargetEvaluation, NormalizedInput


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _positive_class_index(classes: Any, positive_label: int = 1) -> int:
    cls_list = [int(c) for c in classes]
    if positive_label not in cls_list:
        raise ValueError(f"Positive label {positive_label} not found in classes_={cls_list}")
    return cls_list.index(positive_label)


def _apply_calibrator(calibrator: dict[str, Any], raw_prob: float) -> float:
    method = calibrator.get("method")
    if method == "raw":
        score = float(raw_prob)
    elif method == "sigmoid":
        clipped = min(max(float(raw_prob), 1e-6), 1.0 - 1e-6)
        logit = np.array([[math.log(clipped / (1.0 - clipped))]], dtype=np.float64)
        pos_idx = int(calibrator["positive_class_index"])
        score = float(calibrator["estimator"].predict_proba(logit)[0, pos_idx])
    elif method == "isotonic":
        score = float(calibrator["estimator"].predict(np.array([float(raw_prob)], dtype=np.float64))[0])
    else:
        raise ValueError(f"Unsupported calibrator method: {method}")
    if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score):
        raise ValueError(f"Non-finite calibrated score: {score!r}")
    if not 0.0 <= score <= 1.0:
        raise ValueError(f"Calibrated score out of [0, 1]: {score}")
    return float(score)


@dataclass(frozen=True)
class LoadedMlBundle:
    """Validated, hash-verified ML artifact bundle."""

    manifest: ModelManifest
    pipeline: Any
    calibrator: dict[str, Any]
    metadata: dict[str, Any]
    positive_class_index: int
    max_text_chars: int = 10000
    trained_sklearn_version: str = "UNKNOWN"
    runtime_sklearn_version: str = sklearn.__version__
    sklearn_version_match: bool = True
    load_warnings: tuple[str, ...] = ()

    @classmethod
    def load(cls, bundle_dir: Path, *, strict_version: bool = False) -> LoadedMlBundle:
        manifest_path = bundle_dir / "manifest.json"
        model_path = bundle_dir / "model.joblib"
        calibrator_path = bundle_dir / "calibrator.joblib"
        metadata_path = bundle_dir / "bundle_metadata.json"

        for p in (manifest_path, model_path, calibrator_path, metadata_path):
            if not p.is_file():
                raise FileNotFoundError(f"Missing required bundle file: {p.name}")

        manifest = ModelManifest.model_validate_json(manifest_path.read_text(encoding="utf-8"))
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

        if _sha256_file(model_path) != manifest.model_sha256:
            raise ValueError("Model artifact SHA-256 mismatch")
        if _sha256_file(calibrator_path) != manifest.calibrator_sha256:
            raise ValueError("Calibrator artifact SHA-256 mismatch")

        trained_sk = str(metadata.get("environment", {}).get("sklearn_version", "UNKNOWN"))
        runtime_sk = sklearn.__version__
        version_match = trained_sk == runtime_sk
        if strict_version and not version_match:
            raise ValueError(
                f"scikit-learn version mismatch: bundle trained with {trained_sk}, runtime has {runtime_sk}"
            )

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            pipeline = joblib.load(model_path)
            calibrator = joblib.load(calibrator_path)
        load_warnings = tuple(f"{w.category.__name__}: {w.message}" for w in caught)

        if not isinstance(calibrator, dict) or calibrator.get("fit_split") != manifest.calibration_fit_split:
            raise ValueError("Calibrator fit_split disagrees with ModelManifest")
        if calibrator.get("method") != metadata.get("calibration_method"):
            raise ValueError("Calibrator method disagrees with bundle_metadata.json")

        clf = pipeline.named_steps["clf"]
        pos_idx = _positive_class_index(clf.classes_, positive_label=1)
        meta_classes = metadata.get("classes")
        if meta_classes is not None and [int(c) for c in clf.classes_] != [int(c) for c in meta_classes]:
            raise ValueError("Classifier classes_ disagree with bundle_metadata.json")
        if metadata.get("positive_class_index") is not None and int(metadata["positive_class_index"]) != pos_idx:
            raise ValueError("positive_class_index disagrees with bundle_metadata.json")

        return cls(
            manifest=manifest,
            pipeline=pipeline,
            calibrator=calibrator,
            metadata=metadata,
            positive_class_index=pos_idx,
            max_text_chars=int(metadata.get("max_text_chars", 10000)),
            trained_sklearn_version=trained_sk,
            runtime_sklearn_version=runtime_sk,
            sklearn_version_match=version_match,
            load_warnings=load_warnings,
        )

    def score_text(self, text: str, *, timeout_ms: float | None = None) -> float:
        """Score a single non-empty text snapshot and enforce finite [0, 1] and timeout."""
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Text snapshot is empty")
        if len(text) > self.max_text_chars:
            raise ValueError("Text snapshot exceeds max_text_chars")

        t0 = time.perf_counter()
        probs = self.pipeline.predict_proba([text])
        raw_prob = float(probs[0, self.positive_class_index])
        if not math.isfinite(raw_prob) or not 0.0 <= raw_prob <= 1.0:
            raise ValueError(f"Invalid raw probability: {raw_prob!r}")
        calibrated = _apply_calibrator(self.calibrator, raw_prob)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        if timeout_ms is not None and elapsed_ms > timeout_ms:
            raise TimeoutError(f"Inference exceeded timeout budget ({elapsed_ms:.2f}ms > {timeout_ms:.2f}ms)")
        return calibrated


class SklearnCalibratedInference(CalibratedInference):
    """CalibratedInference adapter for AnalysisService (TEXT / TEXT_URL text-only scoring)."""

    def __init__(self, bundle: LoadedMlBundle, *, timeout_ms: float | None = None) -> None:
        self._bundle = bundle
        self._timeout_ms = timeout_ms

    @property
    def manifest(self) -> ModelManifest:
        return self._bundle.manifest

    def predict(self, normalized: NormalizedInput) -> float:
        if normalized.profile not in self._bundle.manifest.supported_profiles:
            raise UnsupportedProfileError(f"Unsupported profile: {normalized.profile}")
        if normalized.text_context is None or not normalized.text_context.normalized_text.strip():
            raise AnalysisUnavailableError("NormalizedInput has no non-empty text_context for ML scoring.")
        try:
            return self._bundle.score_text(
                normalized.text_context.normalized_text,
                timeout_ms=self._timeout_ms,
            )
        except Exception as exc:
            raise AnalysisUnavailableError(f"ML inference failed: {type(exc).__name__}") from exc


class CoreTargetMlPort(MlPort):
    """MlPort adapter for CoreSession; requires explicit per-(target_id, snapshot_hash) text snapshot."""

    def __init__(
        self,
        bundle: LoadedMlBundle,
        *,
        snapshot_texts: Mapping[tuple[str, str], str] | None = None,
        timeout_ms: float | None = None,
    ) -> None:
        self._bundle = bundle
        self._snapshot_texts = {} if snapshot_texts is None else snapshot_texts
        self._timeout_ms = timeout_ms

    def _resolve_snapshot_text(self, target: CoreTargetEvaluation, snapshot_hash: str) -> str | None:
        # Never fabricate input from target_id, reported_answers, or other targets.
        text = self._snapshot_texts.get((target.target_id, snapshot_hash))
        if not isinstance(text, str) or not text.strip():
            return None
        return text

    def check_input(self, target: CoreTargetEvaluation, snapshot_hash: str) -> MlInputCheck:
        text = self._resolve_snapshot_text(target, snapshot_hash)
        if text is None:
            return MlInputCheck(input_valid=False, reason="MISSING_TEXT_SNAPSHOT", internal_error=False)
        if len(text) > self._bundle.max_text_chars:
            return MlInputCheck(input_valid=False, reason="TEXT_TOO_LONG", internal_error=False)
        return MlInputCheck(input_valid=True, reason="OK", internal_error=False)

    def predict(self, target: CoreTargetEvaluation, snapshot_hash: str) -> MlOutput:
        mv = self._bundle.manifest.model_version
        cv = self._bundle.manifest.calibration_version
        text = self._resolve_snapshot_text(target, snapshot_hash)
        if text is None:
            return MlOutput(
                status="INVALID",
                score=None,
                model_version=mv,
                calibration_version=cv,
                error_code="MISSING_TEXT_SNAPSHOT",
            )
        try:
            score = self._bundle.score_text(text, timeout_ms=self._timeout_ms)
            return MlOutput(
                status="VALID",
                score=score,
                model_version=mv,
                calibration_version=cv,
                error_code=None,
            )
        except TimeoutError:
            return MlOutput(
                status="TIMEOUT",
                score=None,
                model_version=mv,
                calibration_version=cv,
                error_code="ML_TIMEOUT",
            )
        except Exception:
            return MlOutput(
                status="INVALID",
                score=None,
                model_version=mv,
                calibration_version=cv,
                error_code="ML_INFERENCE_ERROR",
            )


class ClassifierOnlyFusion:
    """F0 evaluation adapter. Proposal only, CORE retains authority and disagreement gates."""
    version = "f0-classifier-only-add01-v1"

    def __init__(self, model_version: str, calibration_version: str):
        if not model_version or not calibration_version:
            raise ValueError("Explicit paired model and calibration required")
        self.model_version,self.calibration_version=model_version,calibration_version

    def fuse(self, target, ml_output, snapshot_hash):
        from eng01.application import FusionOutput
        score=ml_output.score
        if (not snapshot_hash or ml_output.status!='VALID'
                or ml_output.model_version!=self.model_version
                or ml_output.calibration_version!=self.calibration_version
                or isinstance(score,bool) or not isinstance(score,(float,int))
                or not math.isfinite(score) or not 0<=score<=1):
            return FusionOutput('ERROR',fusion_version=self.version,error_code='F0_INVALID_MODEL_OUTPUT')
        from eng01.rulebase import load_decision_policy
        policy=load_decision_policy()
        if policy.uncertainty_low<=score<=policy.uncertainty_high:
            return FusionOutput('ABSTAINED',fusion_version=self.version,error_code='MODEL_UNCERTAINTY')
        level='HIGH' if score>=policy.high_risk_threshold else 'MEDIUM' if score>policy.uncertainty_high else 'LOW'
        return FusionOutput('VALID',proposed_level=level,fusion_version=self.version)


class EvidenceBoundClassifier(CoreTargetMlPort):
    """Resolve current original evidence at prediction time, including after restore."""
    def __init__(self, bundle, resolve_case):
        super().__init__(bundle)
        self.resolve_case = resolve_case

    def _resolve_snapshot_text(self, target, snapshot_hash):
        case = self.resolve_case(snapshot_hash)
        if case is None:
            return None
        sources = {row.source.source_id: row.source.content for row in case.sources}
        passages = []
        for ref in (target.input_evidence or target.evidence):
            source = sources.get(ref.source_id)
            if source and 0 <= ref.start < ref.end <= len(source):
                passages.append(source[ref.start:ref.end])
        return ' '.join(dict.fromkeys(passages)) or None
