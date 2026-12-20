"""B05 closeout probe residuals used on dev, with case-specific gaps preserved."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

OPENED = Path(__file__).resolve().parent / "fixtures/delivery_b05_closeout/gold.jsonl"
IDS = {"CL-08", "CL-13", "CL-14", "CL-16", "CL-24"}
ROWS = [
    row for line in OPENED.read_text("utf8").splitlines()
    if (row := json.loads(line))["query_id"] in IDS
]


@pytest.mark.parametrize("row", ROWS, ids=[r["query_id"] for r in ROWS])
def test_repaired_support_with_untruncated_candidates(row):
    pairs = split_requirements(row["question"])
    assert len(pairs) == len(row["clauses"])
    for (clause, context), gold in zip(pairs, row["clauses"], strict=True):
        ids = () if rejection(clause, context) else select_support(CAPABILITIES, required_aspects(clause, context))
        if gold["sufficient_sets"]:
            assert set(ids) in [set(lane) for lane in gold["sufficient_sets"]]
        else:
            assert not ids


def test_prospectus_reference_does_not_skip_intervening_document():
    question = "Bản cáo bạch quỹ mở đã công bố. Tài liệu tiếp theo là giấy phép. Nó phải được cập nhật khi nào?"
    pair, = split_requirements(question)
    assert "prospectus_update" not in required_aspects(*pair)
