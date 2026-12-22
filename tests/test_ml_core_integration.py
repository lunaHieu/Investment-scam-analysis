"""Tests for ML bundle loading, error handling, Kaggle/backend parity, and offline CORE routing."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import joblib
import numpy as np
import pytest

from eng01.application import (
    AgentOutput,
    AnalysisService,
    AnalysisUnavailableError,
    CoreSession,
    RoutingConfig,
    UnsupportedProfileError,
)
from eng01.application.ports import ExtractionResult
from eng01.contracts import AnalyzeRequest, CaseInput, CaseMessage, CaseSource, Source
from eng01.domain import CoreTargetEvaluation, evaluate_core_case
from eng01.infrastructure.ml_inference import (
    CoreTargetMlPort,
    LoadedMlBundle,
    SklearnCalibratedInference,
    _apply_calibrator,
    _positive_class_index,
    build_target_snapshot_texts,
    make_core_target_ml_port,
)
from eng01.infrastructure.config import Settings

BUNDLE_DIR = Path("artifacts/ml_kaggle_v1/m1_selected")


class _StubExtractor:
    def extract(self, normalized):
        return ExtractionResult(rulebase_version="rb-test", matches=(), complete=True)


class _StubAgentPort:
    def __init__(self):
        self.calls = 0

    def review(self, target, *, provisional_level, fusion_output, kn_output, asked_fields, turns_remaining, snapshot_hash):
        self.calls += 1
        return AgentOutput(
            status="SUFFICIENT",
            proposed_label=provisional_level,
            agent_version="agent-stub-1",
        )


def _dummy_target(target_id: str = "goi_a") -> CoreTargetEvaluation:
    return CoreTargetEvaluation(
        target_id=target_id,
        matched_rules=("FIN_R01",),
        matched_combinations=(),
        score=3,
        rb_level="MEDIUM",
        evidence=(),
        missing_facts=(),
        has_immediate_payment=False,
        has_unresolved_withdrawal_request=False,
        is_complete=False,
        obligations=(),
        retracted=False,
    )


@pytest.mark.skipif(not BUNDLE_DIR.exists(), reason="Trained M1 bundle not present")
def test_real_bundle_loads_and_matches_reference_parity():
    bundle = LoadedMlBundle.load(BUNDLE_DIR)
    ref_items = json.loads((BUNDLE_DIR / "reference_io.json").read_text(encoding="utf-8"))
    svc = AnalysisService(
        engine_version="test-engine",
        extractor=_StubExtractor(),
        inference=SklearnCalibratedInference(bundle),
    )
    for item in ref_items[:10]:
        score = bundle.score_text(item["text"])
        assert abs(score - item["calibrated_score"]) < 1e-9

    # Exercise AnalysisService with TEXT and TEXT_URL
    res_text = svc.execute(AnalyzeRequest(text=ref_items[0]["text"]))
    assert res_text.model_version == bundle.manifest.model_version
    assert res_text.calibration_version == bundle.manifest.calibration_version
    assert 0.0 <= res_text.p1_assessment.calibrated_risk_score <= 1.0

    res_text_url = svc.execute(AnalyzeRequest(text=f"{ref_items[0]['text']} https://example.org/offer"))
    assert 0.0 <= res_text_url.p1_assessment.calibrated_risk_score <= 1.0


@pytest.mark.skipif(not BUNDLE_DIR.exists(), reason="Trained M1 bundle not present")
def test_bundle_rejects_tampered_checksums_missing_files_and_calibrator_mismatch(tmp_path: Path):
    copy_dir = tmp_path / "bundle"
    shutil.copytree(BUNDLE_DIR, copy_dir)

    # 1. Tampered model_sha256
    manifest = json.loads((copy_dir / "manifest.json").read_text(encoding="utf-8"))
    manifest["model_sha256"] = "0" * 64
    (copy_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="Model artifact SHA-256 mismatch"):
        LoadedMlBundle.load(copy_dir)

    # Restore manifest, tamper calibrator_sha256
    shutil.copy(BUNDLE_DIR / "manifest.json", copy_dir / "manifest.json")
    manifest = json.loads((copy_dir / "manifest.json").read_text(encoding="utf-8"))
    manifest["calibrator_sha256"] = "f" * 64
    (copy_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="Calibrator artifact SHA-256 mismatch"):
        LoadedMlBundle.load(copy_dir)

    # Restore manifest, mismatch calibrator fit_split
    shutil.copy(BUNDLE_DIR / "manifest.json", copy_dir / "manifest.json")
    cal = joblib.load(copy_dir / "calibrator.joblib")
    cal["fit_split"] = "test"
    joblib.dump(cal, copy_dir / "calibrator.joblib")
    # Update hash to isolate fit_split check
    import hashlib
    manifest["calibrator_sha256"] = hashlib.sha256((copy_dir / "calibrator.joblib").read_bytes()).hexdigest()
    (copy_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="fit_split"):
        LoadedMlBundle.load(copy_dir)

    # Missing file
    (copy_dir / "calibrator.joblib").unlink()
    with pytest.raises(FileNotFoundError):
        LoadedMlBundle.load(copy_dir)


def test_strict_sklearn_version_guard_and_blinded_vi_annotation_sheet(tmp_path: Path):
    if BUNDLE_DIR.exists():
        copy_dir = tmp_path / "ver_bundle"
        shutil.copytree(BUNDLE_DIR, copy_dir)
        meta = json.loads((copy_dir / "bundle_metadata.json").read_text(encoding="utf-8"))
        meta["environment"]["sklearn_version"] = "0.0.0-mismatch"
        (copy_dir / "bundle_metadata.json").write_text(json.dumps(meta), encoding="utf-8")

        loaded = LoadedMlBundle.load(copy_dir, strict_version=False)
        assert loaded.sklearn_version_match is False
        with pytest.raises(ValueError, match="scikit-learn version mismatch"):
            LoadedMlBundle.load(copy_dir, strict_version=True)

    from eng01.mlops.vi_challenge import build_vi_challenge_dataset
    import csv

    vi_data = tmp_path / "vi_data"
    vi_man = tmp_path / "vi_man"
    manifest = build_vi_challenge_dataset(out_data_dir=vi_data, out_manifest_dir=vi_man)
    assert manifest["is_synthetic"] is True
    assert manifest["review_status"] == "PRELIMINARY_AI_NEEDS_TWO_HUMAN_ADJUDICATION"
    with (vi_data / "annotation_sheet_for_2_humans.csv").open(encoding="utf-8-sig", newline="") as f:
        sheet = list(csv.DictReader(f))
    assert len(sheet) == 36
    assert "preliminary_ai_label" not in sheet[0]
    assert all(r["annotator_1_label"] == "" and r["annotator_2_label"] == "" for r in sheet)


def test_error_conditions_out_of_range_nan_timeout_and_inverted_classes():
    assert _positive_class_index([1, 0], positive_label=1) == 0
    with pytest.raises(ValueError, match="Non-finite"):
        _apply_calibrator({"method": "raw"}, float("nan"))
    with pytest.raises(ValueError, match="Non-finite"):
        _apply_calibrator({"method": "raw"}, float("inf"))
    with pytest.raises(ValueError, match="out of \\[0, 1\\]"):
        _apply_calibrator({"method": "raw"}, 1.25)

    if BUNDLE_DIR.exists():
        bundle = LoadedMlBundle.load(BUNDLE_DIR)
        inf = SklearnCalibratedInference(bundle, timeout_ms=0.0)
        svc = AnalysisService(engine_version="test-engine", extractor=_StubExtractor(), inference=inf)

        # URL_ONLY rejected before predict
        with pytest.raises(UnsupportedProfileError):
            svc.execute(AnalyzeRequest(url="https://example.org"))

        # Timeout raises AnalysisUnavailableError (never returns 0.0)
        long_text = (
            "We guarantee 30% monthly profit on every crypto deposit with zero risk and instant withdrawal."
        )
        with pytest.raises(AnalysisUnavailableError):
            svc.execute(AnalyzeRequest(text=long_text))

        # MlPort timeout returns TIMEOUT (never VALID 0.0)
        port = CoreTargetMlPort(bundle, snapshot_texts={("goi_a", "snap1"): "Guaranteed 30% monthly profit."}, timeout_ms=0.0)
        out = port.predict(_dummy_target("goi_a"), "snap1")
        assert out.status == "TIMEOUT"
        assert out.score is None

        # Missing snapshot rejected (never uses target_id)
        chk = port.check_input(_dummy_target("goi_a"), "missing_snap")
        assert chk.input_valid is False
        assert chk.reason == "MISSING_TEXT_SNAPSHOT"


@pytest.mark.skipif(not BUNDLE_DIR.exists(), reason="Trained M1 bundle not present")
def test_offline_core_routing_harness_with_real_bundle():
    bundle = LoadedMlBundle.load(BUNDLE_DIR)
    medium_case = CaseInput(
        case_id="case-med-1",
        sources=(
            CaseSource(
                source=Source(
                    source_id="s1",
                    kind="TEXT",
                    content="Chuyen vien tu van goi A: lenh rut von bi giu, can nop them phi xu ly.",
                ),
                provenance="SIMULATED",
            ),
        ),
        messages=(CaseMessage(message_id="m1", source_id="s1", speaker="Chuyên viên tư vấn"),),
    )

    # 1. MEDIUM with ML disabled -> NOT_RUN / DISABLED_BY_CONFIG -> Agent
    agent_off = _StubAgentPort()
    sess_off = CoreSession(
        case_id="case-med-1",
        owner_id="owner-1",
        config=RoutingConfig(ml_enabled=False, fusion_config_present=False),
        agent_port=agent_off,
    )
    res_off = sess_off.evaluate_case(medium_case, owner_id="owner-1")
    t_off = res_off.targets[0]
    assert t_off.ml_status == "NOT_RUN"
    assert t_off.ml_score is None
    assert t_off.gates.M.reason == "DISABLED_BY_CONFIG"
    assert agent_off.calls == 1

    # 2. MEDIUM with ML enabled + real MlPort + unapproved Fusion -> UNAVAILABLE (BLOCKED_FUSION_POLICY)
    # First compute exact snap_hash by inspecting or mapping via a small wrapper
    agent_on = _StubAgentPort()
    seen_snaps = {}

    class _SnapAwareMlPort(CoreTargetMlPort):
        def check_input(self, target, snapshot_hash):
            seen_snaps[(target.target_id, snapshot_hash)] = medium_case.sources[0].source.content
            return super().check_input(target, snapshot_hash)

    cfg_on = RoutingConfig(
        ml_enabled=True,
        ml_config_present=True,
        fusion_config_present=False,
        model_version=bundle.manifest.model_version,
        calibration_version=bundle.manifest.calibration_version,
    )
    sess_on = CoreSession(
        case_id="case-med-1",
        owner_id="owner-1",
        config=cfg_on,
        ml_port=_SnapAwareMlPort(bundle, snapshot_texts=seen_snaps),
        agent_port=agent_on,
    )
    res_on = sess_on.evaluate_case(medium_case, owner_id="owner-1")
    t_on = res_on.targets[0]
    assert t_on.ml_status == "VALID"
    assert 0.0 <= t_on.ml_score <= 1.0
    assert t_on.processing_status == "UNAVAILABLE"
    assert t_on.processing_reason == "FUSION_NOT_CONFIGURED"
    assert agent_on.calls == 0

    # 3. HIGH skips ML -> Agent
    high_case = CaseInput(
        case_id="case-high-1",
        sources=(
            CaseSource(
                source=Source(
                    source_id="s1",
                    kind="TEXT",
                    content="Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và cam kết rút vốn không mất thêm phí ngoài.",
                ),
                provenance="USER_PROVIDED",
            ),
            CaseSource(
                source=Source(
                    source_id="s2",
                    kind="TEXT",
                    content="Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.",
                ),
                provenance="USER_PROVIDED",
            ),
        ),
        messages=(
            CaseMessage(message_id="m1", source_id="s1", speaker="Chuyên viên tư vấn A"),
            CaseMessage(message_id="m2", source_id="s2", speaker="Chuyên viên tư vấn A"),
        ),
    )
    agent_high = _StubAgentPort()
    sess_high = CoreSession(
        case_id="case-high-1",
        owner_id="owner-1",
        config=cfg_on,
        ml_port=CoreTargetMlPort(bundle, snapshot_texts={}),
        agent_port=agent_high,
    )
    res_high = sess_high.evaluate_case(high_case, owner_id="owner-1")
    assert res_high.targets[0].rb_level == "HIGH"
    assert res_high.targets[0].ml_status == "NOT_RUN"
    assert res_high.targets[0].gates.M.reason == "HIGH_ROUTE"
    assert agent_high.calls == 1

    # 4. LOW early exit skips ML
    low_case = CaseInput(
        case_id="case-low-1",
        sources=(
            CaseSource(
                source=Source(
                    source_id="s1",
                    kind="TEXT",
                    content="Chuyên viên tư vấn A: gói Alpha-01 miễn phí rút, trừ thẳng vào số dư, không mất thêm phí ngoài.",
                ),
                provenance="USER_PROVIDED",
            ),
        ),
        messages=(CaseMessage(message_id="m1", source_id="s1", speaker="Chuyên viên tư vấn A"),),
    )
    sess_low = CoreSession(
        case_id="case-low-1",
        owner_id="owner-1",
        config=cfg_on,
        ml_port=CoreTargetMlPort(bundle, snapshot_texts={}),
        agent_port=_StubAgentPort(),
    )
    res_low = sess_low.evaluate_case(low_case, owner_id="owner-1")
    assert res_low.targets[0].rb_level == "LOW"
    assert res_low.targets[0].processing_reason == "LOW_EARLY_EXIT"
    assert res_low.targets[0].ml_status == "NOT_RUN"


def test_build_target_snapshot_texts_isolates_targets_and_excludes_user_reported():
    case = CaseInput(
        case_id="case-multi",
        sources=(
            CaseSource(
                source=Source(source_id="s1", kind="TEXT", content="Chuyen vien A: goi Alpha-01 lenh rut von bi giu."),
                provenance="USER_PROVIDED",
            ),
            CaseSource(
                source=Source(source_id="s2", kind="TEXT", content="Chuyen vien B: goi Beta-02 can nop them phi mo khoa."),
                provenance="USER_PROVIDED",
            ),
            CaseSource(
                source=Source(source_id="ans_1", kind="TEXT", content="Khach hang tra loi sau quyet dinh."),
                provenance="USER_REPORTED",
            ),
        ),
        messages=(
            CaseMessage(message_id="m1", source_id="s1", speaker="Chuyên viên A"),
            CaseMessage(message_id="m2", source_id="s2", speaker="Chuyên viên B"),
            CaseMessage(message_id="m_ans_1", source_id="ans_1", speaker="Khách hàng"),
        ),
    )
    ev = evaluate_core_case(case)
    snaps = build_target_snapshot_texts(case, ev, "snap-123")
    alpha_key = next(k for k in snaps if "alpha" in k[0].lower())
    beta_key = next(k for k in snaps if "beta" in k[0].lower())
    assert "Alpha-01" in snaps[alpha_key] and "Beta-02" not in snaps[alpha_key]
    assert "Beta-02" in snaps[beta_key] and "Alpha-01" not in snaps[beta_key]
    assert "Khach hang tra loi" not in snaps[alpha_key]
    assert "Khach hang tra loi" not in snaps[beta_key]

    vi_v2_bundle = Path("artifacts/ml_vi_v2/m1_vi_v2_selected")
    if vi_v2_bundle.exists():
        loaded = LoadedMlBundle.load(vi_v2_bundle, prefer_portable=True)
        assert loaded.portable_runtime is not None and loaded.load_warnings == ()
        port = CoreTargetMlPort(loaded, snapshot_texts=snaps)
        for t in ev.targets:
            if (t.target_id, "snap-123") in snaps:
                assert port.check_input(t, "snap-123").input_valid is True
                out = port.predict(t, "snap-123")
                assert out.status == "VALID" and 0.0 <= out.score <= 1.0
                # Stale snapshot hash must be rejected
                assert port.check_input(t, "stale-snap").input_valid is False
            else:
                assert t.target_id == "DEFAULT_TARGET"
                assert port.check_input(t, "snap-123").reason == "MISSING_TEXT_SNAPSHOT"


def test_m1_vi_v3_portable_bundle_and_opt_in_settings() -> None:
    default_settings = Settings(_env_file=None)
    assert default_settings.ml_enabled is False
    assert default_settings.ml_bundle_dir.name == "m1_vi_v3_selected"

    vi_v3_bundle = Path("artifacts/ml_vi_v3/m1_vi_v3_selected")
    if vi_v3_bundle.exists():
        port = make_core_target_ml_port(vi_v3_bundle)
        assert port._bundle.portable_runtime is not None
        assert port._bundle.load_warnings == ()
        assert "m1-vi-v3" in port._bundle.manifest.model_version
        scam_score = port._bundle.score_text("Cam kết lợi nhuận 30% mỗi tháng, bao lỗ 100%, chuyển cọc giữ chỗ ngay.")
        benign_score = port._bundle.score_text("Ngân hàng nhắc khách hàng tuyệt đối không chuyển tiền đặt cọc cho cá nhân.")
        assert 0.0 <= benign_score < scam_score <= 1.0
