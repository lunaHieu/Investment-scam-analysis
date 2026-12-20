"""Previously observed qualification gaps and neighboring cases."""
import json
from datetime import date
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import B05Retrieval, Hit, rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

FIXTURES = Path(__file__).resolve().parent / "fixtures"
OPENED = FIXTURES / "delivery_b05_closeout_confirmation/gold.jsonl"
DEV_IDS = {"CF-09", "CF-11", "CF-18"}
ROWS = [r for line in OPENED.read_text("utf8").splitlines() if (r := json.loads(line))["query_id"] in DEV_IDS]


def assess(q):
    out = []
    for clause, context in split_requirements(q):
        gap = rejection(clause, context)
        supported = () if gap else select_support(CAPABILITIES, required_aspects(clause, context))
        out.append((set(supported), gap))
    return out


@pytest.mark.parametrize("row", ROWS, ids=[r["query_id"] for r in ROWS])
def test_opened_confirmation_residual(row):
    actual = assess(row["question"])
    assert len(actual) == len(row["clauses"])
    for (evidence, gap), gold in zip(actual, row["clauses"], strict=True):
        if gold["sufficient_sets"]:
            assert evidence in [set(ids) for ids in gold["sufficient_sets"]]
        else:
            assert not evidence
            assert gap == ("OUT_OF_SCOPE" if gold["missing_reason"] == "OOS" else "CASE_FACT_UNVERIFIED")


@pytest.mark.parametrize(("q", "expected"), [
    ("Tôi hỏi giao dịch từ xa phải cung cấp thông tin về chi phí thế nào thay vì hỏi về thuốc.", {"consumer-37"}),
    ("Điều lệ quỹ mở đã sửa. Bản cáo bạch vừa được sửa. Ai chấp thuận lần đó?", set()),
    ("Lệnh mua quỹ mở do người khác thanh toán thay. Tra thông tin nhận diện trên phiếu lệnh.", set()),
    ("Một bên thứ ba vừa đặt lệnh mua quỹ mở và thanh toán thay. Tra thông tin nhận diện trên phiếu lệnh.", {"fund-31-third-payer"}),
    ("Thông điệp ghi “Ngân hàng xác nhận thanh toán qua email được không”. Tra thời hạn đại diện.", {"civil-140"}),
])
def test_local_contrasts(q, expected):
    assert set().union(*(ids for ids, _ in assess(q))) == expected


def test_r2_recovers_missing_clause_without_an_extra_embedding(monkeypatch):
    from scripts.evaluate_b05_block_c import reviewed

    _, _, chunks, sources = reviewed()
    request = next(r["question"] for line in
                   (FIXTURES / "delivery_b05_closeout/gold.jsonl").read_text("utf8").splitlines()
                   if (r := json.loads(line))["query_id"] == "CL-15")
    ids = ["electronic-11"] + [k for k in chunks if k not in {"electronic-11", "fund-32-sell-destination"}][:19]
    dense_calls = []

    def dense(q, day, eligible, until):
        dense_calls.append(q)
        return tuple(Hit(k, 1.0) for k in ids)

    retriever = B05Retrieval(None, chunks=chunks, sources=sources, rights=lambda: frozenset(sources),
                              mode="R2", corpus_digest="a"*64, dense=dense,
                              vector_release="test", profile="test")
    monkeypatch.setattr(retriever, "_lexical", lambda q, *args: (
        tuple(Hit(k, 1.0) for k in ids) if q == request else
        (Hit("fund-32-sell-destination", 1.0), Hit("electronic-11", 0.5))
    ))
    ranking, plans = retriever.evaluate(request, date(2026, 4, 1))
    assert len(ranking) == len({hit.chunk_id for hit in ranking}) == 20
    assert [plan[1] for plan in plans] == [("fund-32-sell-destination",), ("electronic-11",)]
    assert dense_calls == [request]
