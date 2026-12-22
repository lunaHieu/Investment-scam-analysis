"""Offline/runtime artifact loader and inference adapters for CalibratedInference and MlPort.

Strictly independent of eng01.mlops; verifies SHA-256, label mapping, calibrator pairing,
profile support, and output bounds before returning any probability.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
import warnings
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import sklearn

from eng01.application import MlInputCheck, MlOutput, MlPort
from eng01.application.ports import AnalysisUnavailableError, CalibratedInference, UnsupportedProfileError
from eng01.contracts import CaseInput, ModelManifest
from eng01.domain import CoreCaseEvaluation, CoreTargetEvaluation, NormalizedInput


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


def _sigmoid(z: float) -> float:
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


_WS_COLLAPSE_RE = re.compile(r"\s\s+")


class PortableM1Runtime:
    """Version-agnostic NumPy/stdlib inference engine for TF-IDF + LogisticRegression + Calibrator."""

    def __init__(self, spec: dict[str, Any], arrays: dict[str, np.ndarray]) -> None:
        self.spec = spec
        self.clf_coef = arrays["clf_coef"]
        self.clf_intercept = float(arrays["clf_intercept"][0])
        self.clf_classes = [int(c) for c in arrays["clf_classes"]]
        self.pos_idx = _positive_class_index(self.clf_classes, positive_label=1)

        self.transformers: list[dict[str, Any]] = []
        offset = 0
        for t in spec["transformers"]:
            vocab: dict[str, int] = t["vocabulary"]
            idf = arrays[f"{t['name']}_idf"]
            dim = len(idf)
            self.transformers.append({
                "analyzer": t["analyzer"],
                "min_n": int(t["ngram_range"][0]),
                "max_n": int(t["ngram_range"][1]),
                "lowercase": bool(t["lowercase"]),
                "sublinear_tf": bool(t["sublinear_tf"]),
                "pattern": re.compile(t.get("token_pattern", r"(?u)\b\w\w+\b")),
                "vocab": vocab,
                "idf": idf,
                "coef": self.clf_coef[offset : offset + dim],
            })
            offset += dim

        cal = spec["calibrator"]
        self.cal_method = cal["method"]
        self.cal_fit_split = cal["fit_split"]
        if self.cal_method == "sigmoid":
            self.cal_coef = float(arrays["cal_coef"][0])
            self.cal_intercept = float(arrays["cal_intercept"][0])
            self.cal_classes = [int(c) for c in arrays["cal_classes"]]
            self.cal_pos_idx = int(cal["positive_class_index"])
        elif self.cal_method == "isotonic":
            self.cal_x = arrays["cal_x_thresholds"]
            self.cal_y = arrays["cal_y_thresholds"]

    def _extract_ngrams(self, text: str, t: dict[str, Any]) -> Counter[str]:
        doc = text.lower() if t["lowercase"] else text
        counts: Counter[str] = Counter()
        min_n, max_n = t["min_n"], t["max_n"]
        if t["analyzer"] == "word":
            tokens = t["pattern"].findall(doc)
            n_tok = len(tokens)
            for n in range(min_n, max_n + 1):
                if n == 1:
                    counts.update(tokens)
                elif n_tok >= n:
                    counts.update(" ".join(tokens[i : i + n]) for i in range(n_tok - n + 1))
        elif t["analyzer"] == "char_wb":
            doc = _WS_COLLAPSE_RE.sub(" ", doc)
            for w in doc.split():
                padded = f" {w} "
                w_len = len(padded)
                for n in range(min_n, max_n + 1):
                    if w_len >= n:
                        counts.update(padded[i : i + n] for i in range(w_len - n + 1))
        else:
            raise ValueError(f"Unsupported analyzer: {t['analyzer']}")
        return counts

    def score_text(self, text: str) -> float:
        logit = self.clf_intercept
        for t in self.transformers:
            counts = self._extract_ngrams(text, t)
            vocab = t["vocab"]
            idf = t["idf"]
            coef = t["coef"]
            sublinear = t["sublinear_tf"]
            sq_sum = 0.0
            dot_val = 0.0
            for term, tf in counts.items():
                idx = vocab.get(term)
                if idx is None:
                    continue
                tf_val = 1.0 + math.log(tf) if sublinear else float(tf)
                w = tf_val * float(idf[idx])
                sq_sum += w * w
                dot_val += w * float(coef[idx])
            if sq_sum > 0.0:
                logit += dot_val / math.sqrt(sq_sum)

        p_col1 = _sigmoid(logit)
        raw_prob = p_col1 if self.pos_idx == 1 else (1.0 - p_col1)

        if self.cal_method == "raw":
            score = raw_prob
        elif self.cal_method == "sigmoid":
            clipped = min(max(raw_prob, 1e-6), 1.0 - 1e-6)
            z = math.log(clipped / (1.0 - clipped))
            p_cal_col1 = _sigmoid(self.cal_coef * z + self.cal_intercept)
            score = p_cal_col1 if self.cal_pos_idx == 1 else (1.0 - p_cal_col1)
        elif self.cal_method == "isotonic":
            score = float(np.interp(raw_prob, self.cal_x, self.cal_y))
        else:
            raise ValueError(f"Unsupported calibrator method: {self.cal_method}")

        if not math.isfinite(score) or not 0.0 <= score <= 1.0:
            raise ValueError(f"Invalid calibrated score: {score!r}")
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
    portable_runtime: PortableM1Runtime | None = None

    @classmethod
    def load(
        cls,
        bundle_dir: Path,
        *,
        strict_version: bool = False,
        prefer_portable: bool = True,
    ) -> LoadedMlBundle:
        manifest_path = bundle_dir / "manifest.json"
        model_path = bundle_dir / "model.joblib"
        calibrator_path = bundle_dir / "calibrator.joblib"
        metadata_path = bundle_dir / "bundle_metadata.json"
        portable_spec_path = bundle_dir / "portable_model.json"
        portable_npz_path = bundle_dir / "portable_arrays.npz"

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

        has_portable = portable_spec_path.is_file() and portable_npz_path.is_file()
        if prefer_portable and has_portable:
            files_meta = metadata.get("files", {})
            if "portable_model.json" in files_meta and _sha256_file(portable_spec_path) != files_meta["portable_model.json"]:
                raise ValueError("portable_model.json SHA-256 mismatch")
            if "portable_arrays.npz" in files_meta and _sha256_file(portable_npz_path) != files_meta["portable_arrays.npz"]:
                raise ValueError("portable_arrays.npz SHA-256 mismatch")

            spec = json.loads(portable_spec_path.read_text(encoding="utf-8"))
            with np.load(portable_npz_path) as npz:
                arrays = {k: npz[k] for k in npz.files}
            portable = PortableM1Runtime(spec, arrays)
            if portable.cal_fit_split != manifest.calibration_fit_split:
                raise ValueError("Calibrator fit_split disagrees with ModelManifest")
            if portable.cal_method != metadata.get("calibration_method"):
                raise ValueError("Calibrator method disagrees with bundle_metadata.json")
            meta_classes = metadata.get("classes")
            if meta_classes is not None and portable.clf_classes != [int(c) for c in meta_classes]:
                raise ValueError("Classifier classes_ disagree with bundle_metadata.json")
            if metadata.get("positive_class_index") is not None and int(metadata["positive_class_index"]) != portable.pos_idx:
                raise ValueError("positive_class_index disagrees with bundle_metadata.json")
            return cls(
                manifest=manifest,
                pipeline=None,
                calibrator={"method": portable.cal_method, "fit_split": portable.cal_fit_split},
                metadata=metadata,
                positive_class_index=portable.pos_idx,
                max_text_chars=int(metadata.get("max_text_chars", 10000)),
                trained_sklearn_version=trained_sk,
                runtime_sklearn_version=runtime_sk,
                sklearn_version_match=True,
                load_warnings=(),
                portable_runtime=portable,
            )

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
            portable_runtime=None,
        )

    def score_text(self, text: str, *, timeout_ms: float | None = None) -> float:
        """Score a single non-empty text snapshot and enforce finite [0, 1] and timeout."""
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Text snapshot is empty")
        if len(text) > self.max_text_chars:
            raise ValueError("Text snapshot exceeds max_text_chars")

        t0 = time.perf_counter()
        if self.portable_runtime is not None:
            calibrated = self.portable_runtime.score_text(text)
        else:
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


def build_target_snapshot_texts(
    case: CaseInput,
    evaluation: CoreCaseEvaluation,
    snapshot_hash: str,
) -> dict[tuple[str, str], str]:
    """Build per-(target_id, snapshot_hash) text snapshots strictly from each target's pre-decision evidence sources."""
    sources_by_id = {cs.source.source_id: cs for cs in case.sources}
    snapshots: dict[tuple[str, str], str] = {}
    for target in evaluation.targets:
        seen_sids: list[str] = []
        for ev in target.evidence:
            if ev.source_id not in seen_sids:
                seen_sids.append(ev.source_id)
        parts: list[str] = []
        for sid in seen_sids:
            cs = sources_by_id.get(sid)
            if cs is None or cs.source.kind != "TEXT" or cs.provenance == "USER_REPORTED":
                continue
            txt = cs.source.content.strip()
            if txt:
                parts.append(txt)
        if parts:
            snapshots[(target.target_id, snapshot_hash)] = "\n".join(parts)
    return snapshots


def make_core_target_ml_port(
    bundle_dir: Path,
    *,
    timeout_ms: float | None = 50.0,
) -> CoreTargetMlPort:
    """Load a portable ML bundle and wrap it in a target-isolated CoreTargetMlPort."""
    bundle = LoadedMlBundle.load(bundle_dir, prefer_portable=True)
    return CoreTargetMlPort(bundle, timeout_ms=timeout_ms)
