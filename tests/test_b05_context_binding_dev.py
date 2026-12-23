"""Development checks for context binding in B05 reference retrieval."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

AUTHORITY_V10 = Path(__file__).resolve().parent / "fixtures/delivery_b05_authority_document_v10"
DEV_IDS = ("AD-05", "AD-14", "AD-16")
DEV_ROWS = [
    row for line in (AUTHORITY_V10 / "gold.jsonl").read_text("utf8").splitlines()
    if (row := json.loads(line))["query_id"] in DEV_IDS
]


def support(question):
    return [
        (select_support(CAPABILITIES, required_aspects(clause, context)) if not reason else (), reason)
        for clause, context in split_requirements(question)
        for reason in (rejection(clause, context),)
    ]


@pytest.mark.parametrize("row", DEV_ROWS, ids=DEV_IDS)
def test_v10_residual(row):
    pairs = support(row["question"])
    assert len(pairs) == len(row["clauses"])
    for (sources, reason), gold in zip(pairs, row["clauses"], strict=True):
        if gold["sufficient_sets"]:
            assert set(sources) in [set(alt) for alt in gold["sufficient_sets"]]
        else:
            assert not sources and reason == "CASE_FACT_UNVERIFIED"


@pytest.mark.parametrize(("background", "question", "expected"), [
    ("Quỹ mở Lam Sơn đã sửa điều lệ. Bản sao được lưu trong hồ sơ.",
     "Ai thông qua đợt đó?", ("fund-4-charter",)),
    ("Quỹ mở Lam Sơn đã sửa điều lệ. Bản cáo bạch vừa được cập nhật.",
     "Ai thông qua đợt đó?", ()),
    ("Quỹ mở Lam Sơn đã sửa điều lệ. Quỹ mở Mai Hà cũng đã sửa điều lệ.",
     "Ai thông qua đợt đó?", ()),
    ("Quỹ mở Lam Sơn đã sửa điều lệ. Quỹ mở Mai Hà cũng đã sửa điều lệ.",
     "Ai thông qua đợt đó của quỹ mở Lam Sơn?", ("fund-4-charter",)),
    ("Điều lệ quỹ mở Lam Sơn đã sửa. Điều lệ quỹ mở Mai Hà chưa sửa.",
     "Ai thông qua đợt đó?", ()),
    ("Quỹ mở Lam Sơn đã sửa điều lệ. Bản sao đã được lưu. Bản in được đóng dấu.",
     "Ai thông qua đợt đó?", ()),
])
def test_charter_subject_scope(background, question, expected):
    assert support(f"{background} {question}") == [(expected, None)]


@pytest.mark.parametrize(("background", "expected"), [
    ("Pháp nhân khác đặt lệnh mua chứng chỉ quỹ mở và trả tiền thay.", ("fund-31-third-payer",)),
    ("Pháp nhân khác đặt lệnh mua chứng chỉ quỹ mở và công ty Hạ Chi trả tiền thay.", ()),
    ("Pháp nhân khác đặt lệnh mua chứng chỉ quỹ mở, còn nhà đầu tư tự thanh toán.", ()),
    ("Chính nhà đầu tư đặt lệnh mua chứng chỉ quỹ mở và bên khác trả tiền thay.", ()),
    ("Bên khác chỉ đặt lệnh mua chứng chỉ quỹ mở.", ()),
    ("Lệnh mua chứng chỉ quỹ mở do bên khác thanh toán thay.", ()),
    ("Một pháp nhân thực hiện cả việc đặt lệnh mua chứng chỉ quỹ mở và thanh toán thay nhà đầu tư.",
     ("fund-31-third-payer",)),
    ("Lệnh mua chứng chỉ quỹ mở và khoản thanh toán đều do pháp nhân khác thực hiện thay.", ("fund-31-third-payer",)),
])
def test_document_fields_require_joint_actor(background, expected):
    question = "Tra chứng từ và xác nhận phải nêu giá trị thanh toán thế nào."
    assert support(f"{background} {question}") == [(expected, None)]


def test_payment_only_cannot_confirm_order_fields_but_keeps_general_payment_proof():
    question = (
        "Lệnh mua quỹ mở do người khác thanh toán thay. "
        "Tra thông tin nhận diện trên phiếu lệnh; "
        "giải thích căn cứ xác nhận hoàn tất thanh toán qua ngân hàng giám sát."
    )
    assert support(question) == [((), None), (("fund-31-buy-proof",), None)]


def test_verify_transaction_and_ordinary_proof_remain_distinct():
    question = (
        "Chính nhà đầu tư đặt lệnh mua chứng chỉ quỹ mở. "
        "Tra hình thức xác nhận thanh toán qua ngân hàng giám sát "
        "và xác nhận hồ sơ này đã nhận tiền thật chưa."
    )
    assert support(question) == [(("fund-31-buy-proof",), None), ((), "CASE_FACT_UNVERIFIED")]
