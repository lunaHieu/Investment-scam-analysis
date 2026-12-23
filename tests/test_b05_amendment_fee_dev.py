"""Previously observed failures moved to dev with scope-switch controls."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

OLD = Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_followup_v6/gold.jsonl"
DEV = {"RF-07", "RF-13"}
ROWS = [r for line in OLD.read_text("utf8").splitlines() if (r := json.loads(line))["query_id"] in DEV]


@pytest.mark.parametrize("row", ROWS, ids=[r["query_id"] for r in ROWS])
def test_v6_residual(row):
    pairs = split_requirements(row["question"])
    assert len(pairs) == len(row["clauses"])
    for (clause, context), gold in zip(pairs,row["clauses"],strict=True):
        reason = rejection(clause,context)
        evidence = () if reason else select_support(CAPABILITIES,required_aspects(clause,context))
        if gold["sufficient_sets"]:
            assert set(evidence) in [set(alt) for alt in gold["sufficient_sets"]]
        else:
            assert not evidence
            if gold["missing_reason"]=="OOS":
                assert reason=="OUT_OF_SCOPE"


@pytest.mark.parametrize("background,expected",[
    ("quy mo vua sua dieu le",{"charter_amendment"}),
    ("quy mo sua dieu le. cong ty cap nhat ban cao bach",set()),
    ("quy mo sua dieu le va sua ban cao bach",set()),
    ("giay phep vua duoc sua doi",set()),
])
def test_amendment_reference_is_scoped_to_nearest_unambiguous_event(background,expected):
    assert required_aspects("ai thong qua dot sua doi do",background)==expected


@pytest.mark.parametrize("clause,context,expected",[
    ("cho biet phi doi chang con lai la bao nhieu","dai ly bao ve may bay duoc doi","OUT_OF_SCOPE"),
    ("muc phi doi do la bao nhieu","chuyen bay sap phai doi","OUT_OF_SCOPE"),
    ("cho biet phi doi chang","giao dich quoc te",None),
    ("tra phi doi mua lai chung chi quy mo","dai ly bao ve may bay duoc doi",None),
    ("phi doi chang cua chuyen bay la bao nhieu","dang hoi dau tu chung khoan","OUT_OF_SCOPE"),
    ("muc phi cua quy mo xem o dau","ve may bay da duoc cap",None),
])
def test_fee_followup_does_not_override_explicit_domain(clause,context,expected):
    assert rejection(clause,context)==expected
