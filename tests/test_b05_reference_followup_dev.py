"""Observed v5 residuals moved to dev with scope and preface contrasts."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

OLD = Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_effects_v5/gold.jsonl"
DEV = {"EF-02", "EF-07", "EF-08", "EF-10", "EF-15"}
ROWS = [r for line in OLD.read_text("utf8").splitlines() if (r := json.loads(line))["query_id"] in DEV]


@pytest.mark.parametrize("row", ROWS, ids=[r["query_id"] for r in ROWS])
def test_observed_v5_residual(row):
    pairs = split_requirements(row["question"])
    assert len(pairs) == len(row["clauses"])
    for (clause, context), gold in zip(pairs,row["clauses"],strict=True):
        reason = rejection(clause,context)
        evidence = () if reason else select_support(CAPABILITIES,required_aspects(clause,context))
        if gold["sufficient_sets"]:
            assert set(evidence) in [set(a) for a in gold["sufficient_sets"]]
        else:
            assert not evidence
            if gold["missing_reason"]=="OOS":
                assert reason=="OUT_OF_SCOPE"


@pytest.mark.parametrize("query,expected",[
    ("Theo hồ sơ, tòa đã tuyên hợp đồng vô hiệu. Tra nghĩa vụ hoàn trả sau phán quyết này.",{"restitution"}),
    ("Tòa chưa tuyên giao dịch vô hiệu. Tra nghĩa vụ hoàn trả sau phán quyết đó.",set()),
    ("Tòa đã tuyên hợp đồng không vô hiệu. Tra nghĩa vụ hoàn trả sau phán quyết đó.",set()),
    ("Tòa đã tuyên giao dịch vô hiệu. Tòa khác vừa ra phán quyết về một khoản vay khác. Tra nghĩa vụ hoàn trả sau phán quyết đó.",set()),
    ("Quỹ mở đã bổ sung điều lệ. Ai có thẩm quyền thông qua việc đó?",{"charter_amendment"}),
    ("Quỹ mở thay đổi điều lệ. Sau đó quỹ sửa bản cáo bạch. Thay đổi đó do cơ quan nào thông qua?",set()),
    ("Hồ sơ ghi thay đổi điều lệ quỹ mở. Bây giờ tra thời hạn đại diện.",{"representation_term"}),
])
def test_followup_uses_nearest_consistent_event(query,expected):
    pair, = split_requirements(query)
    assert required_aspects(*pair)==expected


def test_meta_preamble_ignored_and_specific_request_kept():
    pairs=split_requirements("Tôi muốn tra ba nội dung: Tra thời hạn đại diện; tra phạm vi đại diện.")
    assert [required_aspects(*p) for p in pairs]==[{"representation_term"},{"representation_scope"}]
    pair,=split_requirements("Tôi cần tra thời hạn đại diện.")
    assert required_aspects(*pair)=={"representation_term"}


def test_subject_switch_retains_financial_request_after_travel_story():
    pair,=split_requirements("Tôi vừa đặt vé máy bay. Tra quy định về phạm vi đại diện.")
    assert not rejection(*pair)
    assert required_aspects(*pair)=={"representation_scope"}
