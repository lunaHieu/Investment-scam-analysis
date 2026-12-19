"""Previously observed residuals converted to regression and scope controls."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import required_aspects, select_support, split_requirements

OLD = Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_support_v2/gold.jsonl"
DEV = {
    "RC-04", "RC-05", "RC-07", "RC-08", "RC-15", "RC-16", "RC-17", "RC-20",
}
ROWS = [r for line in OLD.read_text("utf8").splitlines()
        if (r := json.loads(line))["query_id"] in DEV]


@pytest.mark.parametrize("row",ROWS,ids=[r["query_id"] for r in ROWS])
def test_observed_residual_becomes_dev(row):
    from eng01.infrastructure.knowledge_support import CAPABILITIES
    clauses=split_requirements(row["question"])
    assert len(clauses)==len(row["clauses"])
    for (query, context), gold in zip(clauses,row["clauses"],strict=True):
        if gold["sufficient_sets"]:
            assert not rejection(query)
            assert select_support(CAPABILITIES,required_aspects(query,context)) in tuple(
                tuple(x) for x in gold["sufficient_sets"])
        else:
            assert rejection(query) or not required_aspects(query,context)


def test_quoted_confirmation_is_not_asked():
    clauses=split_requirements('Người bán nói “đã xác nhận thanh toán chưa?”. Tra quy định về phạm vi đại diện.')
    assert len(clauses)==1
    assert required_aspects(*clauses[0])=={"representation_scope"}


def test_explicit_subject_wins_over_prior_evidence_domain():
    clauses=split_requirements(
        "Theo Bộ luật Tố tụng hình sự, tra tiêu chí chứng cứ dữ liệu điện tử; "
        "theo Luật Giao dịch điện tử, dữ liệu điện tử có giá trị chứng cứ thế nào?")
    assert len(clauses)==2
    assert required_aspects(*clauses[0])=={"criminal_digital_proof"}
    assert required_aspects(*clauses[1])=={"electronic_proof"}


def test_new_product_does_not_inherit_open_fund_status():
    clauses=split_requirements(
        "Tra cách tính giá mua lại chứng chỉ quỹ mở; "
        "mức giá cụ thể của ví trò chơi xem ở đâu?")
    assert len(clauses)==2
    assert required_aspects(*clauses[0])=={"redemption_price"}
    assert rejection(clauses[1][0])=="OUT_OF_SCOPE"
    assert "fee_disclosure" not in required_aspects(*clauses[1])
