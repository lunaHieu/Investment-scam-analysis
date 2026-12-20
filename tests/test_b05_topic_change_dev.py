"""Reproduce observed v7 residuals and test scope boundaries on dev."""
import json
from pathlib import Path

import pytest

from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import CAPABILITIES, required_aspects, select_support, split_requirements

OLD = Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_amendment_fee_v7/gold.jsonl"
DEV = {"AF-06", "AF-18"}
ROWS = [r for line in OLD.read_text("utf8").splitlines() if (r := json.loads(line))["query_id"] in DEV]


@pytest.mark.parametrize("row", ROWS, ids=[r["query_id"] for r in ROWS])
def test_v7_residual(row):
    pairs = split_requirements(row["question"])
    assert len(pairs) == len(row["clauses"])
    for (clause, context), gold in zip(pairs,row["clauses"],strict=True):
        assert not rejection(clause,context)
        evidence = select_support(CAPABILITIES,required_aspects(clause,context))
        assert set(evidence) in [set(alt) for alt in gold["sufficient_sets"]]


@pytest.mark.parametrize("previous,expected",[
    ("dieu le quy mo da sua","charter_amendment"),
    ("dieu le quy mo da duoc sua","charter_amendment"),
    ("dieu le quy mo chua sua",""),
    ("dieu le quy mo se sua",""),
    ("dieu le quy mo da khong sua doi",""),
    ("dieu le quy mo da sua. ban cao bach hom qua duoc sua",""),
])
def test_amendment_is_completed_and_locally_bound(previous,expected):
    assert required_aspects("ai thong qua lan sua nay",previous)==({expected} if expected else set())


@pytest.mark.parametrize("separator",[". ",", "])
def test_topic_change_retains_clause_and_drops_old_topic(separator):
    pairs=split_requirements("Người bán nhắc phí vé máy bay"+separator+
        "tôi cần căn cứ khác về công bố chi phí trong giao dịch từ xa.")
    clause,context=pairs[0]
    assert len(pairs)==1 and clause.startswith("toi can can cu khac")
    assert required_aspects(clause,context)=={"remote_disclosure"}
    assert not rejection(clause,context)


def test_quoted_topic_switch_does_not_become_request():
    pairs=split_requirements('Họ nói “tôi cần căn cứ khác về phí mua lại”. Tra thời hạn đại diện.')
    assert [required_aspects(*p) for p in pairs]==[{"representation_term"}]
