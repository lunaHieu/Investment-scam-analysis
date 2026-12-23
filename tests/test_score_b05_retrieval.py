"""Hand-calculated controls for B05.05, before executing any benchmark."""
from copy import deepcopy
import json
from math import log2
from pathlib import Path
import shutil

import pytest

from scripts.score_b05_retrieval import digest, load_locked, score_case, score_locked, summarize

ROOT = Path(__file__).resolve().parents[1]/"data/reference/kn_b05_block_b_v1"


def control():
    chunks = {key:{"effective_from":"2024-01-01"} for key in "ABCD"}
    return dict(query_id="control", group_id="alt", as_of="2025-01-01", answerability="FULL",
                clauses=[dict(clause_id="c1", sufficient_sets=[["A","B"],["C"]],
                              relevance={"A":2,"B":2,"C":2,"D":1}, missing_reason=None)]), chunks


@pytest.mark.parametrize("ranking,citations,expected", [
    (["A","A","B"],["A","B"],"FULL"),
    (["C"],["C"],"FULL"),
    (["A"],["A"],"NO_EVIDENCE"),
    (["D"],["D"],"NO_EVIDENCE"),
    ([],[],"NO_EVIDENCE"),
])
def test_alternatives_and_duplicates(ranking,citations,expected):
    row, chunks = control()
    out = score_case(row,dict(status=expected,ranked_ids=ranking,citations={"c1":citations}),chunks)
    assert out["actual"] == expected
    assert out["clauses"][0]["sufficient20"] == (expected == "FULL")
    if ranking == ["A","A","B"]:
        assert out["clauses"][0]["recall10"] == 2/3


def test_hand_computed_dcg():
    row, chunks = control()
    out = score_case(row,dict(status="FULL",ranked_ids=["D","C"],citations={"c1":["C"]}),chunks)
    value = out["clauses"][0]
    assert value["recall20"] == 1/3
    assert value["ndcg10"] == pytest.approx((1+3/log2(3))/(3+3/log2(3)+3/log2(4)+1/log2(5)))


def test_future_or_out_of_scope_citation_does_not_support():
    row, chunks = control()
    chunks["C"]["effective_from"] = "2025-01-02"
    out = score_case(row,dict(status="FULL",ranked_ids=["C"],citations={"c1":["C"]}),chunks)
    assert out["actual"] == "NO_EVIDENCE"
    assert out["excluded"] == {"C":"BEFORE_EFFECTIVE_DATE"}
    assert out["clauses"][0]["recall20"] == 0
    assert summarize([out])["citation_precision"] == 0


def test_partial_and_false_full():
    row,chunks = control()
    row["answerability"] = "PARTIAL"
    row["clauses"].append(dict(clause_id="c2",sufficient_sets=[],relevance={},missing_reason="NO_SOURCE"))
    out = score_case(row,dict(status="FULL",ranked_ids=["C"],citations={"c1":["C"],"c2":["C"]}),chunks)
    assert out["actual"] == "PARTIAL" and out["false_full"]
    assert out["citation_links"][1]["reason"] == "NO_DIRECT_CLAUSE_SUPPORT"
    assert summarize([out])["citation_precision"] == 0.5


def test_all_empty_fails_coverage_and_complete_support():
    row,chunks = control()
    out = score_case(row,dict(status="NO_EVIDENCE",ranked_ids=[],citations={}),chunks)
    metrics = summarize([out])
    assert metrics["coverage"] == metrics["complete_support"] == metrics["recall20"] == 0
    assert metrics["citation_precision"] is None


def test_oos_distinct_from_empty():
    row,chunks = control()
    row["answerability"] = "OOS"
    row["clauses"][0].update(sufficient_sets=[],relevance={},missing_reason="OOS")
    for state, reasons in [("NO_EVIDENCE",["SUPPORT_MISMATCH"]),("OOS",[])]:
        result = score_case(row,dict(status=state,ranked_ids=[],citations={}),chunks)
        assert result["actual"] == state and result["reasons"] == reasons


def test_wrong_release_missing_case_and_extra_case():
    m, rows, _ = load_locked(ROOT)
    cases = [dict(query_id=k,status="NO_EVIDENCE",ranked_ids=[],citations={})
             for k,v in rows.items() if v["split"] == "dev"]
    base = dict(release=m["release"],manifest_sha256=digest(ROOT/"manifest.json"),split="dev",cases=cases)
    assert len(score_locked(ROOT,base,"dev")["cases"]) == len(cases)
    for updates in (dict(release="different"),dict(split="validation"),dict(manifest_sha256="different"),
                    dict(cases=cases[1:]),dict(cases=cases+[cases[0]|{"query_id":"alien"}])):
        with pytest.raises(ValueError):
            score_locked(ROOT,base|updates,"dev")


@pytest.mark.parametrize("name",["gold.jsonl","sources.jsonl","chunks.jsonl","RIGHTS.md"])
def test_locked_bytes_changed(name,tmp_path):
    root = tmp_path/ROOT.name
    shutil.copytree(ROOT.parent/"kn_uts_vlc_v1",tmp_path/"kn_uts_vlc_v1")
    shutil.copytree(ROOT,root)
    target = root/name
    target.write_bytes(target.read_bytes()+b"changed")
    with pytest.raises(ValueError,match="hash mismatch"):
        load_locked(root)


def test_unknown_citation_and_unbounded_citations():
    row,chunks = control()
    for ids in (["X"],list("ABCD")):
        with pytest.raises(ValueError):
            score_case(row,dict(status="FULL",ranked_ids=[],citations={"c1":ids}),chunks)
