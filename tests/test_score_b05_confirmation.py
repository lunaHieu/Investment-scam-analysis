"""Frozen follow-up contrasts for scorer behavior on novel rankings."""
import pytest

from scripts.score_b05_retrieval import score_case, summarize


@pytest.mark.parametrize("cut", [9,10,19,20])
def test_cutoff_boundary_preserves_rank_of_invalid_candidates(cut):
    chunks = {f"x{i}":{"effective_from":"2024-01-01"} for i in range(cut)}
    chunks["good"] = {"effective_from":"2020-01-01"}
    row = dict(query_id="q",group_id="g",as_of="2023-01-01",answerability="FULL",
               clauses=[dict(clause_id="v",relevance={"good":2},sufficient_sets=[["good"]],missing_reason=None)])
    out = score_case(row,dict(status="FULL",ranked_ids=[*list(chunks)[:-1],"good"],
                              citations={"v":["good"]}),chunks)
    clause = out["clauses"][0]
    assert clause["recall10"] == int(cut < 10)
    assert clause["recall20"] == int(cut < 20)
    assert clause["sufficient20"] == (cut < 20)
    assert out["excluded"] == {f"x{i}":"BEFORE_EFFECTIVE_DATE" for i in range(cut)}


def test_historical_note_outside_checked_window():
    chunks = {"note":{"effective_from":"2024-01-01","checked_as_of":"2024-08-01"}}
    row = dict(query_id="q",group_id="g",as_of="2024-08-02",answerability="NO_EVIDENCE",
               clauses=[dict(clause_id="v",relevance={},sufficient_sets=[],missing_reason="WINDOW")])
    out = score_case(row,dict(status="FULL",ranked_ids=["note"],citations={"v":["note"]}),chunks)
    assert out["excluded"] == {"note":"OUTSIDE_CHECKED_WINDOW"}
    assert out["false_full"] and out["actual"] == "NO_EVIDENCE"


def test_same_group_variants_count_once_for_false_full():
    base = dict(query_id="q1",group_id="g",expected="NO_EVIDENCE",declared="FULL",
                actual="NO_EVIDENCE",clauses=[],citation_links=[],reasons=["STATUS_WITHOUT_SUPPORT"],
                false_full=True)
    out = summarize([base,base|{"query_id":"q2"}])
    assert out["false_full"] == 2 and out["false_full_groups"] == 1
