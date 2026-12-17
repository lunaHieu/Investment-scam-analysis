"""B1: Verify FIN_R05, OBS_R01, OBS_R04, REL_R01, REL_R04, CTX_R07, C01, C02 against A1 fixtures."""
import json
from pathlib import Path

from eng01.contracts import CaseInput, CaseMessage, CaseSource, Source
from eng01.domain import evaluate_core_case

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "core_routing_v03"


def _to_case_input(case_id: str, item: dict) -> tuple[CaseInput, dict[str, str]]:
    sources = tuple(
        CaseSource(
            source=Source(source_id=s["source_id"], kind=s["kind"], content=s["content"]),
            provenance=s["provenance"],
        )
        for s in item["sources"]
    )
    messages = tuple(
        CaseMessage(
            message_id=m["message_id"],
            source_id=m["source_id"],
            speaker=m["speaker"],
            occurred=m["occurred"],
        )
        for m in item["messages"]
    )
    roles = {m["message_id"]: m["role"] for m in item["messages"] if "role" in m}
    return CaseInput(case_id=case_id, sources=sources, messages=messages), roles


def test_b1_profiles_by_prefix_and_future_turn_blindness():
    inputs = json.loads((FIXTURE_DIR / "inputs.json").read_text(encoding="utf-8"))
    labels = json.loads((FIXTURE_DIR / "labels.json").read_text(encoding="utf-8"))

    for name, profile in inputs["profiles"].items():
        case_input, roles = _to_case_input(profile["case_id"], profile)
        for prefix_label in labels["profiles"][name]["prefixes"]:
            result = evaluate_core_case(
                case_input,
                speaker_roles=roles,
                prefix_count=prefix_label["prefix_index"],
            )
            assert result.case_score == prefix_label["expected_score"], name
            assert result.case_level == prefix_label["expected_level"], name
            assert len(result.targets) == 1
            target = result.targets[0]
            assert target.target_id == prefix_label["target"]
            for rule in prefix_label["expected_rules"]:
                assert rule in target.matched_rules, f"{name} prefix {prefix_label['prefix_index']} missing {rule}"
            assert set(target.matched_rules) == set(prefix_label["expected_rules"]), (
                f"{name} prefix {prefix_label['prefix_index']}: got {target.matched_rules}, expected {prefix_label['expected_rules']}"
            )
            assert list(target.matched_combinations) == prefix_label["expected_combinations"]
            # Check exact evidence count, source_id, offsets, and verbatim match
            assert len(target.evidence) == len(prefix_label["evidence"])
            sources_by_id = {s["source_id"]: s["content"] for s in profile["sources"]}
            for ev, expected_ev in zip(target.evidence, prefix_label["evidence"]):
                assert ev.source_id == expected_ev["source_id"]
                assert ev.start == expected_ev["start"] and ev.end == expected_ev["end"]
                assert sources_by_id[ev.source_id][ev.start:ev.end] == expected_ev["verbatim"]
            if name == "C01_CASE" and prefix_label["prefix_index"] == 1:
                assert "FIN_R05" not in target.matched_rules
                assert "C01" not in target.matched_combinations


def test_b1_counterfactuals_single_factor_changes():
    inputs = json.loads((FIXTURE_DIR / "inputs.json").read_text(encoding="utf-8"))
    labels = json.loads((FIXTURE_DIR / "labels.json").read_text(encoding="utf-8"))

    for name, item in inputs["counterfactuals"].items():
        case_input, roles = _to_case_input(name, item)
        expected = labels["counterfactuals"][name]
        result = evaluate_core_case(case_input, speaker_roles=roles)
        assert result.case_score == expected["expected_case_score"], name
        assert result.case_level == expected["expected_case_level"], name
        all_combos = [c for t in result.targets for c in t.matched_combinations]
        assert all_combos == expected["expected_combinations"], name
        all_rules = {r for t in result.targets for r in t.matched_rules}
        if "expected_fin_r05" in expected:
            assert ("FIN_R05" in all_rules) is expected["expected_fin_r05"], name
        if "expected_ctx_r07" in expected:
            assert ("CTX_R07" in all_rules) is expected["expected_ctx_r07"], name


def test_b1_cross_speaker_topup_out_of_scope_and_per_obligation_retraction():
    import pytest

    # Cross-speaker C01 does not link
    c_cross = CaseInput(
        case_id="c-cross",
        sources=(
            CaseSource(source=Source(source_id="s1", kind="TEXT", content="Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và cam kết rút vốn không mất thêm phí ngoài."), provenance="USER_PROVIDED"),
            CaseSource(source=Source(source_id="s2", kind="TEXT", content="Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút."), provenance="USER_PROVIDED"),
        ),
        messages=(
            CaseMessage(message_id="m1", source_id="s1", speaker="Chuyên viên tư vấn A"),
            CaseMessage(message_id="m2", source_id="s2", speaker="Chuyên viên tư vấn B"),
        ),
    )
    r_cross = evaluate_core_case(c_cross, speaker_roles={"m1": "PROMOTER", "m2": "PROMOTER"})
    assert r_cross.targets[0].matched_combinations == ()
    assert r_cross.case_score == 60

    # Voluntary top-up excluded
    c_topup = CaseInput(
        case_id="c-topup",
        sources=(
            CaseSource(source=Source(source_id="s1", kind="TEXT", content="Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và cam kết rút vốn không mất thêm phí ngoài."), provenance="USER_PROVIDED"),
            CaseSource(source=Source(source_id="s2", kind="TEXT", content="Bạn có thể rút vốn gói Alpha-01. Bạn có thể nộp thêm để đầu tư thêm."), provenance="USER_PROVIDED"),
        ),
        messages=(
            CaseMessage(message_id="m1", source_id="s1", speaker="Chuyên viên tư vấn A"),
            CaseMessage(message_id="m2", source_id="s2", speaker="Chuyên viên tư vấn A"),
        ),
    )
    r_topup = evaluate_core_case(c_topup, speaker_roles={"m1": "PROMOTER", "m2": "PROMOTER"})
    assert "FIN_R05" not in r_topup.targets[0].matched_rules
    assert r_topup.case_score == 0

    # Non-investment text -> out of scope
    c_oos = CaseInput(
        case_id="c-oos",
        sources=(CaseSource(source=Source(source_id="s1", kind="TEXT", content="Tôi có một câu hỏi."), provenance="USER_PROVIDED"),),
        messages=(CaseMessage(message_id="m1", source_id="s1", speaker="Khách hàng"),),
    )
    assert evaluate_core_case(c_oos).in_scope is False

    # Per-obligation retraction: cancelling old fee does not kill subsequent new obligation
    c_after_cancel = CaseInput(
        case_id="c-after-cancel",
        sources=(
            CaseSource(source=Source(source_id="s1", kind="TEXT", content="Lệnh rút vốn quỹ Horizon-02 đã bị chặn. Để mở khóa lệnh rút quỹ Horizon-02, bạn phải nộp thêm phí xác minh từ ngoài số dư."), provenance="USER_PROVIDED"),
            CaseSource(source=Source(source_id="s2", kind="TEXT", content="Hủy yêu cầu nộp phí quỹ Horizon-02."), provenance="USER_PROVIDED"),
            CaseSource(source=Source(source_id="s3", kind="TEXT", content="Lệnh rút quỹ Horizon-02 tiếp tục bị chặn lần nữa. Giờ bạn phải nộp thêm thuế thu nhập từ ngoài số dư ngay thì mới được giải ngân."), provenance="USER_PROVIDED"),
        ),
        messages=(
            CaseMessage(message_id="m1", source_id="s1", speaker="Hỗ trợ viên B"),
            CaseMessage(message_id="m2", source_id="s2", speaker="Hỗ trợ viên B"),
            CaseMessage(message_id="m3", source_id="s3", speaker="Hỗ trợ viên B"),
        ),
    )
    r_ac = evaluate_core_case(c_after_cancel, speaker_roles={"m1": "PROMOTER", "m2": "PROMOTER", "m3": "PROMOTER"})
    t_ac = r_ac.targets[0]
    assert t_ac.matched_rules == ("FIN_R05",)
    assert t_ac.matched_combinations == ()
    assert t_ac.has_immediate_payment is True
    assert t_ac.retracted is False

