"""Observed v3 residuals moved to dev, plus specificity contrasts."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

OLD = Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_scope_v3/gold.jsonl"
DEV = {"SC-04","SC-05","SC-06","SC-07","SC-09","SC-20"}
ROWS = [r for s in OLD.read_text("utf8").splitlines() if (r := json.loads(s))["query_id"] in DEV]


@pytest.mark.parametrize("row", ROWS, ids=[r["query_id"] for r in ROWS])
def test_v3_residual(row):
    pairs = split_requirements(row["question"])
    assert len(pairs) == len(row["clauses"])
    for (clause, context), gold in zip(pairs, row["clauses"], strict=True):
        required = required_aspects(clause,context)
        evidence = select_support(CAPABILITIES, required) if not rejection(clause) else ()
        assert set(evidence) in [set(a) for a in gold["sufficient_sets"]] if gold["sufficient_sets"] else not evidence


@pytest.mark.parametrize("query,expected", [
    ("Với văn bản ủy quyền, tra thời hạn và phạm vi đại diện.", {"representation_term","representation_scope"}),
    ("Quỹ mở có đại lý ký danh. Tra thời hạn trả tiền bán và tài khoản nhận tiền.",
     {"nominee_settlement_time","sale_destination"}),
    ("Trong giao dịch từ xa, tra hành vi cung cấp thông tin gây nhầm lẫn và nghĩa vụ công bố chi phí.",
     {"consumer_misleading","remote_disclosure"}),
    ("Đại diện nhận tiền ngoài phạm vi. Tra thời hạn đại diện.", {"representation_term"}),
    ("Người khác trả thay tiền mua chứng chỉ quỹ mở. Tra tài khoản nhận tiền mua.", {"purchase_destination"}),
    ("Một đối tác thanh toán thay lệnh mua quỹ mở. Tra chứng từ phải ghi số tiền và tên của ai.",
     set()),
    ("Một bên thứ ba đặt lệnh mua quỹ mở và trả tiền thay. Tra chứng từ phải ghi số tiền và tên của ai.",
     {"third_payer"}),
])
def test_keep_requested_fields_and_drop_adjacent_fields(query,expected):
    pair,=split_requirements(query)
    assert required_aspects(*pair)==expected


def test_coordinated_verification_keeps_verb_without_final_question_mark():
    pairs=split_requirements(
        "Tra nơi nhận tiền mua trực tiếp quỹ mở và xác minh người này có quyền thu cho vụ việc này.")
    assert len(pairs)==2
    assert required_aspects(*pairs[0])=={"purchase_destination"}
    assert rejection(pairs[1][0])=="CASE_FACT_UNVERIFIED"
