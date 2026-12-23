"""Locked annotations are validated without invoking the detector."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import unicodedata

import pytest

FIX = Path(__file__).parent / "fixtures/fin03_fin04_independent"
REQUIRED = {
    "FIN_R03": {"promoter", "investment_action", "delegated_control_or_order"},
    "FIN_R04": {"payment_request", "investment_target", "recipient_claim", "recipient_basis"},
}


def test_annotation_lock_and_counts():
    manifest = json.loads((FIX / "manifest.json").read_text("utf8"))
    for name, digest in manifest["data_sha256"].items():
        assert sha256((FIX / name).read_bytes()).hexdigest() == digest
    cases = json.loads((FIX / "cases.json").read_text("utf8"))
    assert len(cases) == len({c["id"] for c in cases}) == 48
    for rule, counts in manifest["counts"].items():
        assert dict(Counter(c["expected_label"] for c in cases if c["rule_id"] == rule)) == counts
    assert manifest["independent_review"] == "PENDING"


@pytest.mark.parametrize("case", json.loads((FIX / "cases.json").read_text("utf8")), ids=lambda c: c["id"])
def test_slots_evidence_and_new_records(case):
    assert case["annotation_reason"] and case["stratum"] and case["group_id"]
    for span in (*case["evidence"], *case["slots"].values()):
        assert span["source_id"] == "text"
        assert 0 <= span["start"] < span["end"] <= len(case["text"])
        assert case["text"][span["start"]:span["end"]] == span["text"]
    required = REQUIRED[case["rule_id"]]
    assert set(case["slots"]) <= required
    if case["expected_label"] == "PRESENT":
        assert set(case["slots"]) == required and not case["missing_slots"]
    elif case["expected_label"] == "UNKNOWN":
        assert case["missing_slots"]
        assert set(case["missing_slots"]) <= required | {"assertion_scope"}
        assert not set(case["slots"]) & set(case["missing_slots"])
    else:
        assert case["expected_label"] == "ABSENT" and not case["missing_slots"]
    previous = Path(__file__).parent / "fixtures/extractor_release"
    old_texts = {
        unicodedata.normalize("NFC", row["text"]).casefold()
        for name in ("cases.json", "confirmation.json", "structured.json")
        for row in json.loads((previous / name).read_text("utf8")) if "text" in row
    }
    assert unicodedata.normalize("NFC", case["text"]).casefold() not in old_texts
