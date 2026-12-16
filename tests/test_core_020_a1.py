"""A1: Lock C01/C02 synthetic inputs, separated labels, hashes, and offsets."""
import hashlib
import json
from pathlib import Path

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "core_routing_v03"


def test_a1_inputs_hash_and_evidence_offsets_are_locked():
    inputs_bytes = (FIXTURE_DIR / "inputs.json").read_bytes()
    labels = json.loads((FIXTURE_DIR / "labels.json").read_text(encoding="utf-8"))
    inputs = json.loads(inputs_bytes.decode("utf-8"))

    assert hashlib.sha256(inputs_bytes).hexdigest() == labels["inputs_sha256"]

    all_cases = {**inputs["profiles"], **inputs["counterfactuals"]}
    for profile_name, profile_labels in labels["profiles"].items():
        case_data = all_cases[profile_name]
        sources_by_id = {s["source_id"]: s["content"] for s in case_data["sources"]}
        for prefix in profile_labels["prefixes"]:
            for ev in prefix["evidence"]:
                content = sources_by_id[ev["source_id"]]
                assert content[ev["start"]:ev["end"]] == ev["verbatim"]


def test_a1_counterfactuals_have_distinct_changed_factors():
    inputs = json.loads((FIXTURE_DIR / "inputs.json").read_text(encoding="utf-8"))
    labels = json.loads((FIXTURE_DIR / "labels.json").read_text(encoding="utf-8"))

    assert set(inputs["counterfactuals"].keys()) == set(labels["counterfactuals"].keys())
    for name, item in inputs["counterfactuals"].items():
        assert item["changed_factor"]
        assert item["base"] in inputs["profiles"]
