"""Self-contained model bundle export with SHA-256 verification and ModelManifest validation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import joblib
from sklearn.pipeline import Pipeline

from eng01.contracts import ModelManifest

from .training import apply_calibrator, positive_class_index, raw_positive_proba


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export_bundle(
    *,
    bundle_dir: Path,
    pipeline: Pipeline,
    calibrator: dict[str, Any],
    model_version: str,
    calibration_version: str,
    data_manifest_id: str,
    split_manifest_id: str,
    calibration_fit_split: str,
    reference_samples: list[dict[str, Any]],
    candidate_config: dict[str, Any],
    environment_info: dict[str, Any],
) -> dict[str, Any]:
    """Serialize model, calibrator, validated ModelManifest, and reference I/O parity samples."""
    bundle_dir.mkdir(parents=True, exist_ok=True)
    model_path = bundle_dir / "model.joblib"
    calibrator_path = bundle_dir / "calibrator.joblib"

    joblib.dump(pipeline, model_path, compress=3)
    joblib.dump(calibrator, calibrator_path, compress=3)

    model_sha = sha256_file(model_path)
    calibrator_sha = sha256_file(calibrator_path)

    clf = pipeline.named_steps["clf"]
    classes = [int(c) for c in clf.classes_]
    pos_idx = positive_class_index(classes, positive_label=1)

    manifest = ModelManifest(
        model_version=model_version,
        calibration_version=calibration_version,
        data_manifest_id=data_manifest_id,
        split_manifest_id=split_manifest_id,
        model_sha256=model_sha,
        calibrator_sha256=calibrator_sha,
        calibration_fit_split=calibration_fit_split,
        supported_profiles=("TEXT", "TEXT_URL"),
        positive_label_meaning=(
            "Weakly-labeled suspicious/deceptive investment-related text "
            "(EXPERIMENT_ONLY: Mendeley V2 inherited + Crypto v7 synthetic; not gold-verified fraud)"
        ),
    )

    manifest_path = bundle_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    ref_texts = [s["text"] for s in reference_samples]
    raw_p = raw_positive_proba(pipeline, ref_texts, positive_label=1)
    cal_p = apply_calibrator(calibrator, raw_p)
    ref_records = []
    for s, rp, cp in zip(reference_samples, raw_p, cal_p):
        ref_records.append({
            "sample_id": s["sample_id"],
            "text": s["text"],
            "label": int(s["label"]),
            "raw_score": float(rp),
            "calibrated_score": float(cp),
        })
    ref_path = bundle_dir / "reference_io.json"
    ref_path.write_text(json.dumps(ref_records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    metadata = {
        "schema_version": 1,
        "model_version": model_version,
        "calibration_version": calibration_version,
        "classes": classes,
        "positive_label": 1,
        "positive_class_index": pos_idx,
        "calibration_method": calibrator["method"],
        "supported_profiles": list(manifest.supported_profiles),
        "text_url_capability_note": "TEXT_URL scores normalized text only; URL_ONLY is unsupported.",
        "language_support_note": "Trained overwhelmingly on English/ASCII; Vietnamese/multilingual NOT certified.",
        "max_text_chars": 10000,
        "candidate_config": candidate_config,
        "environment": environment_info,
        "files": {
            "model.joblib": model_sha,
            "calibrator.joblib": calibrator_sha,
            "manifest.json": sha256_file(manifest_path),
            "reference_io.json": sha256_file(ref_path),
        },
    }
    meta_path = bundle_dir / "bundle_metadata.json"
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "bundle_dir": str(bundle_dir),
        "manifest": manifest.model_dump(mode="json"),
        "metadata": metadata,
    }
