"""Previously opened v8 cases and contrasts for interrogatives and ellipsis."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

OLD = Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_topic_change_v8/gold.jsonl"
DEV = {"TC-03", "TC-14", "TC-15"}
ROWS = [r for line in OLD.read_text("utf8").splitlines() if (r := json.loads(line))["query_id"] in DEV]


@pytest.mark.parametrize("row", ROWS, ids=[r["query_id"] for r in ROWS])
def test_v8_residual(row):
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


@pytest.mark.parametrize("lead",[
    "Ai đó phê duyệt lần sửa này",
    "Tin nhắn hỏi ai đã phê duyệt lần sửa này",
    'Họ viết “Ai phê duyệt lần sửa này?”',
])
def test_authority_statement_is_not_a_request(lead):
    clauses = split_requirements(lead+"; tra thời hạn đại diện.")
    assert [required_aspects(*pair) for pair in clauses]==[{"representation_term"}]


@pytest.mark.parametrize("clause,context,result",[
    ("phi doi chang cua lan do la bao nhieu","ve may bay can doi. hang vua phan hoi","OUT_OF_SCOPE"),
    ("phi doi chang cua lan nay la bao nhieu","chuyen bay doi lich. toi dang cho phan hoi","OUT_OF_SCOPE"),
    ("phi doi chang la bao nhieu","ve may bay can doi. hang vua phan hoi",None),
    ("phi doi chang cua lan do la bao nhieu","ve may bay can doi. sau do da doi lich khach san",None),
    ("phi doi chang cua lan do la bao nhieu","ve may bay can doi. quy mo vua doi bieu phi",None),
    ("phi doi cua lan do cho chung chi quy mo","ve may bay can doi. hang vua phan hoi",None),
    ("phi doi chang cua lan do","ve may bay can doi. hop dong moi co noi dung rieng. hang vua phan hoi",None),
])
def test_fee_reference_crosses_only_one_neutral_update(clause,context,result):
    assert rejection(clause,context)==result
