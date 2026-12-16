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
            assert list(target.matched_combinations) == prefix_label["expected_combinations"]
            # Check verbatim offset match
            sources_by_id = {s["source_id"]: s["content"] for s in profile["sources"]}
            for ev in target.evidence:
                assert sources_by_id[ev.source_id][ev.start:ev.end]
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
