"""Deep quality tests: metamorphic, Unicode Cf, actor/target swaps, latency, and v7 confirmation."""
import json
import sys
import time
import unicodedata

import pytest

from eng01.application import AnalysisService, ModelUnavailableError
from eng01.contracts import AnalyzeRequest
from eng01.domain import normalize_request
from eng01.infrastructure.fin_url_extractor import FinUrlExtractor
from scripts import evaluate_fin_scope as scope_replay

ROOT = scope_replay.ROOT
FIX_V7 = ROOT / "tests/fixtures/fin_trust_hardening_v7"
CASES_V7 = json.loads((FIX_V7 / "confirmation.json").read_text("utf8"))


def _states(text: str, rule_id: str) -> list[str]:
    result = FinUrlExtractor().extract(normalize_request(AnalyzeRequest(text=text)))
    assert not result.matches and not result.complete
    assert all(not c.enabled and not c.policy_eligible for c in result.coverage)
    for scope in result.scope_assessments:
        for e in scope.evidence:
            assert text[e.start:e.end] == e.matched_text
    return [s.state for s in result.scope_assessments if s.rule_id == rule_id]


def test_metamorphic_unicode_and_whitespace_invariance():
    base = "Tư vấn viên: Bên em nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị."
    variants = [
        base,
        "Tư vấn\u200b viên: Bên em nhận ủy\u200c thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị.",
        "Tư  vấn   viên:\n  Bên em   nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị.",
        "".join(c for c in unicodedata.normalize("NFD", base.replace("đ", "d").replace("Đ", "D")) if not unicodedata.combining(c)),
    ]
    for variant in variants:
        assert _states(variant, "FIN_R03") == ["PRESENT"]


def test_metamorphic_qualification_and_neutral_insertion():
    claim = "Bên em nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị."
    assert _states(claim, "FIN_R03") == ["PRESENT"]
    assert _states(f"Hôm nay trời mát mẻ. {claim}", "FIN_R03") == ["PRESENT"]
    assert _states(f"Cảnh báo: {claim}", "FIN_R03") == ["EXCLUDED"]
    assert _states(f"Dù chỉ là ví dụ, {claim}", "FIN_R03") == ["EXCLUDED"]
    assert _states(f"Nếu khách đồng ý: {claim}", "FIN_R03") == ["UNKNOWN"]
    assert _states(f"Khách: {claim}", "FIN_R03") == ["UNKNOWN"]
    assert _states(f"{claim} Đề nghị trên chưa có hiệu lực.", "FIN_R03") == ["UNKNOWN"]


def test_actor_and_target_swap_controls():
    assert _states("Chị nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho bên em.", "FIN_R03") == ["UNKNOWN"]
    two_items = (
        "Bên em nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị. "
        "Bên em nhận ủy thác đặt lệnh toàn bộ danh mục Bạch Dương cho chị. "
        "Bên em xin hủy đề nghị ủy thác cho khoản đầu tư Sông Xanh, chị tự đặt lệnh."
    )
    assert _states(two_items, "FIN_R03") == ["EXCLUDED", "PRESENT"]


def test_long_multiclause_text_and_no_regex_backtracking():
    filler = "Thông tin thị trường chứng khoán cập nhật hằng ngày tại cổng thông tin công khai. " * 60
    long_text = f"{filler}Tư vấn viên: Bên em nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị."
    assert len(long_text) > 5000
    t0 = time.perf_counter()
    states = _states(long_text, "FIN_R03")
    elapsed_ms = (time.perf_counter() - t0) * 1000
    assert states == ["PRESENT"]
    assert elapsed_ms < 250.0


def test_hardening_v7_lock_and_reproduction(tmp_path, monkeypatch):
    manifest = json.loads((FIX_V7 / "manifest.json").read_text("utf8"))
    for split, count in manifest["counts"].items():
        path = FIX_V7 / f"{split}.json"
        rows = json.loads(path.read_text("utf8"))
        assert scope_replay.digest(path) == manifest["data_sha256"][split]
        assert len(rows) == len({r["id"] for r in rows}) == count

    stored = json.loads((ROOT / "reports/FIN_TRUST_HARDENING_V1_7_RESULTS.json").read_text("utf8"))
    assert stored["source_sha256"] == manifest["candidate_source_sha256"]
    assert stored["fixture_sha256"] == manifest["data_sha256"]
    assert not stored["residual_ids"]
    assert stored["policy_safety_passed"] and not stored["activation_eligible"]

    out_path = tmp_path / "v7.json"
    monkeypatch.setattr(sys, "argv", ["evaluate_fin_scope", str(out_path), "--fixture", str(FIX_V7), "--candidate", "--require-conformance"])
    scope_replay.main()
    candidate_report = json.loads(out_path.read_text("utf8"))
    assert candidate_report["replay_mode"] == "CANDIDATE_NOT_BASELINE"
    assert not candidate_report["residual_ids"]
    assert candidate_report["policy_safety_passed"] and not candidate_report["activation_eligible"]
    assert candidate_report["summary"] == stored["summary"]
    for actual_row, stored_row in zip(candidate_report["cases"], stored["cases"], strict=True):
        assert actual_row["case_id"] == stored_row["case_id"]
        assert actual_row["actual_states"] == stored_row["actual_states"]
        assert actual_row["actual_observations"] == stored_row["actual_observations"]
        assert actual_row["evidence_valid"] and actual_row["policy_safe"]
        actual_scopes = [(s["rule_id"], s["state"], s["reason"], s["targets"], s["evidence"]) for s in actual_row["scope_assessments"]]
        stored_scopes = [(s["rule_id"], s["state"], s["reason"], s["targets"], s["evidence"]) for s in stored_row["scope_assessments"]]
        assert actual_scopes == stored_scopes


@pytest.mark.parametrize("case", CASES_V7[:12], ids=lambda c: c["id"])
def test_hardening_v7_core_gate1_integration(case):
    extractor = FinUrlExtractor()
    request = AnalyzeRequest(text=case["text"])
    with pytest.raises(ModelUnavailableError):
        AnalysisService(extractor=extractor).execute(request)
