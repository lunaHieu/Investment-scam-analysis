"""B05 privacy, evidence boundary and ranking contrasts."""
from datetime import date
import pytest
from eng01.infrastructure.knowledge_b05 import Hit, eligible_on, reciprocal_rank, rejection
from scripts.evaluate_b05_block_c import _prediction, outbound_preflight


def test_rrf_dedup_and_rank_origin():
    h=lambda key:Hit(key,0.0)
    ranking=reciprocal_rank((h("A"),h("A"),h("B")), (h("B"),h("C")))
    assert [row.chunk_id for row in ranking]==["B","A","C"]
    assert ranking[0].score==pytest.approx(1/61+1/62)


def test_rrf_hard_top20_and_ties():
    a=[Hit(f"a{i:02d}",99) for i in range(21)]
    b=[Hit(f"b{i:02d}",-99) for i in range(21)]
    scores=reciprocal_rank(b,a)
    assert len(scores)==20 and [s.chunk_id for s in scores[:2]]==["a00","b00"]


@pytest.mark.parametrize("text",[
    "xac nhan tai khoan cu the nay da nhan tien",
    "toi chua gui bien lai cua ho so",
    "bieu phi cua quy gia dinh la bao nhieu",
    "muc 15 trong anh cua toi co nam trong bieu phi that khong",
    "xac minh duoc bot trong thuong vu cua toi co that khong",
])
def test_rejection_keeps_private_case_scope_unverified(text):
    assert rejection(text)


def test_oos_gate_leaves_domain_queries_eligible():
    assert rejection("kho quy dinh lieu thuoc cho tre em khong")=="OUT_OF_SCOPE"
    assert rejection("tra quy dinh chung ve cong bo phi cua quy mo") is None


def test_historical_interval_is_inclusive():
    doc=dict(effective_from="2026-02-12",checked_as_of="2026-04-01")
    assert eligible_on(doc,date(2026,4,1))
    assert not eligible_on(doc,date(2026,4,2))
    assert not eligible_on(doc,date(2026,2,11))


def test_labels_are_not_used_to_forge_a_clause_link():
    case=dict(query_id="q",clauses=[dict(clause_id="a"),dict(clause_id="b")])
    out, matched = _prediction(case,(Hit("x",1.0),),(("clause",("x",),None),))
    assert not matched and not out["citations"] and out["ranked_ids"]==["x"]


def test_rights_preflight_blocks_full_corpus_provider():
    out=outbound_preflight()
    assert len(out["sources"])==13
    assert set(out["sources"].values())=={"OFFLINE_ONLY_NO_PROVIDER_ATTESTATION"}
    assert out["gemini_calls"]==out["gemini_bytes"]==0
