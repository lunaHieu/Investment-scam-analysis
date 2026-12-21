"""Tests for portable M1 export/inference, 2-human VI adjudication, and OOF Fusion F1."""
from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from eng01.infrastructure.ml_inference import LoadedMlBundle
from eng01.mlops import (
    cohen_kappa,
    export_portable_m1,
    fit_and_compare_fusion_f1,
    ingest_adjudicated_vi_sheet,
)

KAGGLE_BUNDLE = Path("reports/local/ml-kaggle-v1/kaggle-output-384080124/artifacts/ml_kaggle_v1/m1_selected")


@pytest.mark.skipif(not KAGGLE_BUNDLE.exists(), reason="Kaggle 1.6.1 bundle not present locally")
def test_portable_m1_eliminates_sklearn_version_warnings_with_exact_parity(tmp_path: Path):
    bundle_dir = tmp_path / "bundle"
    shutil.copytree(KAGGLE_BUNDLE, bundle_dir)

    legacy = LoadedMlBundle.load(bundle_dir, prefer_portable=False)
    assert legacy.sklearn_version_match is False
    assert len(legacy.load_warnings) > 0

    hashes = export_portable_m1(bundle_dir=bundle_dir, pipeline=legacy.pipeline, calibrator=legacy.calibrator)
    meta = json.loads((bundle_dir / "bundle_metadata.json").read_text(encoding="utf-8"))
    meta["files"].update(hashes)
    (bundle_dir / "bundle_metadata.json").write_text(json.dumps(meta), encoding="utf-8")

    portable = LoadedMlBundle.load(bundle_dir, prefer_portable=True)
    assert portable.portable_runtime is not None
    assert portable.load_warnings == ()

    ref = json.loads((bundle_dir / "reference_io.json").read_text(encoding="utf-8"))
    for item in ref:
        assert abs(portable.score_text(item["text"]) - item["calibrated_score"]) < 1e-12

    # Tampered portable_model.json must be rejected
    (bundle_dir / "portable_model.json").write_text('{"tampered": true}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="portable_model.json SHA-256 mismatch"):
        LoadedMlBundle.load(bundle_dir, prefer_portable=True)


def test_vi_adjudication_requires_two_humans_and_never_folds_unknown(tmp_path: Path):
    assert cohen_kappa(["1", "0", "1", "0"], ["1", "0", "1", "0"], ("0", "1")) == pytest.approx(1.0)

    bad_sheet = tmp_path / "bad.csv"
    with bad_sheet.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sample_id", "text", "annotator_1_label", "annotator_2_label", "adjudicated_label"])
        w.writeheader()
        w.writerow({"sample_id": "S1", "text": "cam ket lai 30%", "annotator_1_label": "1", "annotator_2_label": "0", "adjudicated_label": ""})
    with pytest.raises(ValueError, match="requires adjudicated_label"):
        ingest_adjudicated_vi_sheet(sheet_csv=bad_sheet, out_data_dir=tmp_path / "d", out_manifest_dir=tmp_path / "m")

    good_sheet = tmp_path / "good.csv"
    rows = [
        ("S1", "cam ket loi nhuan 30% moi thang bao lo", "1", "1", ""),
        ("S2", "nop them phi mo khoa tai khoan ngay hom nay", "1", "1", ""),
        ("S3", "gui tien vao tai khoan ca nhan de kich hoat", "1", "0", "1"),
        ("S4", "lai suat vay ngan hang 10% moi nam theo hop dong", "0", "0", ""),
        ("S5", "khong cam ket loi nhuan co dinh, co rui ro", "0", "0", ""),
        ("S6", "rut tien ve tai khoan chinh chu mien phi", "0", "0", ""),
        ("S7", "canh bao lua dao bao lo 100% la scam", "0", "0", ""),
        ("S8", "chuyen tien phi xac minh moi duoc rut von", "1", "1", ""),
        ("S9", "toi co the hoi ve co phieu duoc khong", "UNKNOWN", "UNKNOWN", ""),
        ("S10", "tuyen dung nhan vien van phong ha noi", "OOS", "OOS", ""),
    ]
    with good_sheet.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sample_id", "text", "annotator_1_label", "annotator_2_label", "adjudicated_label", "evidence_span"])
        w.writeheader()
        for sid, txt, a1, a2, adj in rows:
            w.writerow({"sample_id": sid, "text": txt, "annotator_1_label": a1, "annotator_2_label": a2, "adjudicated_label": adj, "evidence_span": ""})

    man = ingest_adjudicated_vi_sheet(sheet_csv=good_sheet, out_data_dir=tmp_path / "vi_d", out_manifest_dir=tmp_path / "vi_m")
    assert man["iaa_status"] == "TWO_HUMAN_ADJUDICATED"
    assert man["disagreement_count"] == 1
    assert man["unknown_oos_excluded_from_binary"] == 2
    assert man["binary_kept_rows"] == 8
    assert 0.0 < man["raw_agreement"] < 1.0


def test_oof_fusion_f1_rejects_in_sample_and_compares_to_f0():
    oof = {"m1": np.array([0.8, 0.2, 0.9, 0.1]), "m2": np.array([0.7, 0.3, 0.85, 0.15])}
    y = np.array([1, 0, 1, 0])
    with pytest.raises(ValueError, match="in-sample"):
        fit_and_compare_fusion_f1(oof_branch_probs=oof, oof_labels=y, val_branch_probs=oof, val_labels=y, is_oof=False)

    with pytest.raises(ValueError, match="at least 2"):
        fit_and_compare_fusion_f1(oof_branch_probs={"m1": oof["m1"]}, oof_labels=y, val_branch_probs={"m1": oof["m1"]}, val_labels=y, is_oof=True)

    res = fit_and_compare_fusion_f1(oof_branch_probs=oof, oof_labels=y, val_branch_probs=oof, val_labels=y, is_oof=True)
    assert res["branches"] == ["m1", "m2"]
    assert "f1_beats_f0" in res


def test_vi_experiment_corpus_disjoint_and_m2_helpers(tmp_path: Path):
    from eng01.mlops.vi_corpus import build_vi_experiment_corpus
    import sys
    sys.path.insert(0, str(Path("scripts").resolve()))
    from train_m2_bamibert_kaggle import apply_temperature, fit_temperature_scaler, head_tail_encode

    e3_csv = Path("data/evaluation/fin_e3_public_review_v1_approved.csv")
    man = build_vi_experiment_corpus(
        e3_approved_csv=e3_csv if e3_csv.exists() else None,
        out_data_dir=tmp_path / "vi_exp",
        out_manifest_dir=tmp_path / "vi_man",
    )
    assert man["gate_verdict"] == "EXPERIMENT_ONLY"
    assert man["binary_kept_rows"] >= 100

    # Verify M2 head_tail_encode preserves both head and tail tokens
    class _DummyTok:
        cls_token_id = 101
        sep_token_id = 102
        pad_token_id = 0

        def encode(self, text, add_special_tokens=False):
            return [int(x) for x in text.split()]

    enc = head_tail_encode(_DummyTok(), [" ".join(str(i) for i in range(1, 30))], max_length=10)
    ids = enc["input_ids"][0]
    assert len(ids) == 10
    assert ids[0] == 101 and ids[-1] == 102
    assert 1 in ids and 29 in ids  # Both start and end tokens preserved

    # Verify temperature scaling calibration helper
    logits = np.array([-3.0, -1.5, 1.5, 3.0])
    labels = np.array([0, 0, 1, 1])
    temp = fit_temperature_scaler(logits, labels)
    assert 0.1 <= temp <= 10.0
    probs = apply_temperature(logits, temp)
    assert np.all((probs >= 0.0) & (probs <= 1.0))

    # Verify M2 candidate count cap <= 2
    m2_cfgs = json.loads(Path("experiments/ml_kaggle_v1/m2_candidates.json").read_text(encoding="utf-8"))
    assert len(m2_cfgs) <= 2

