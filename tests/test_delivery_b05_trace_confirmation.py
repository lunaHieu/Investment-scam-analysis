"""Frozen confirmation across real CORE inputs and the scoped lexical port."""
from dataclasses import replace
from datetime import date
from pathlib import Path
from shutil import copytree

import pytest

from eng01.application import AgentKnowledgeService, reference_service
from eng01.contracts import CoreEvaluate, KnowledgeClause
from eng01.infrastructure.knowledge_preview import FusionKnowledgeRetriever
from tests.test_core_021_service import Store
from tests.test_core_024_reference import reported
from tests.test_delivery_b05_queries import subject
from tests.test_delivery_b05_trace import ScopedRetriever, review, setup


@pytest.mark.parametrize("second", ["Beta-07","Alpha-010","Grove-42","Chín-04"])
def test_sibling_with_same_public_query_gets_own_result(second):
    case = reported()
    src, msg = case.sources[0], case.messages[0]
    twin = src.model_copy(update={"source":src.source.model_copy(update={
        "source_id":"two","content":src.source.content.replace("Alpha-01",second)})})
    case = case.model_copy(update={"sources":(src,twin),"messages":(
        msg,msg.model_copy(update={"message_id":"two","source_id":"two"}))})
    r = ScopedRetriever()
    receipt = reference_service(Store(),AgentKnowledgeService(r),planned=True).execute(
        "EVALUATE","req","token","k",CoreEvaluate(expected_version=0,case_input=case))
    refs = [t.reference_context for t in receipt.result.targets]
    assert len(refs) == 2 and len(r.calls) == 4
    assert all(ref.retrieval_trace.subqueries == 2 for ref in refs)
    assert len({ref.target_id for ref in refs}) == 2
    assert all(not ref.retrieval_trace.cache_hit for ref in refs)


@pytest.mark.parametrize("rules", [
    ("FIN_R05","FIN_R03"), ("FIN_R05","FIN_R02"), ("FIN_R03","OBS_R04"),
    ("FIN_R01","FIN_R05","FIN_R03"), ("FIN_R01","FIN_R03","OBS_R04"),
])
def test_citation_limit_preserves_pruned_clauses(rules):
    r, _, agent = setup()
    search = r.search

    def multiple(question,as_of):
        item = search(question,as_of)
        idx = len(r.calls)
        citations = tuple(item.citations[0].model_copy(update={"chunk_id":f"cite-{idx}-{j}"}) for j in range(2))
        clauses = tuple(KnowledgeClause(question=question,status="CANDIDATE_RETURNED",
                          citation_ids=(c.chunk_id,)) for c in citations)
        return replace(item,citations=citations,clauses=clauses)

    r.search = multiple
    out = review(agent,subject(*rules)).reference_context
    assert out.status == "PARTIAL"
    assert len(out.citations) == 3 and len(out.clauses) == 2*len(rules)
    assert all(any(f"cite-{i}-" in c.chunk_id for c in out.citations) for i in range(1,len(rules)+1))
    assert sum(c.status=="NO_CANDIDATE_RETURNED" for c in out.clauses) == 2*len(rules)-3


@pytest.mark.parametrize("kind", ["found","partial","empty","error"])
@pytest.mark.parametrize("turn", ["day_change","same_day","argument_changed"])
def test_repeated_attempt_matches_clock_and_target(kind,turn):
    r, _, agent = setup(kind)
    review(agent,subject("FIN_R05"))
    if turn == "day_change":
        agent.clock = lambda: date(2026,12,21)
    target = subject("FIN_R05" if turn != "argument_changed" else "CTX_R02")
    out = review(agent,target)
    reusable = turn == "same_day" and kind != "error"
    assert out.reference_context.retrieval_trace.cache_hit == reusable
    assert len(r.calls) == (1 if reusable else 2)


@pytest.mark.parametrize("rules,fields,combinations,reason", [
    (("FIN_R04",),(),(), "QUERY_UNRESOLVED"),
    (("OBS_R09",),(),("C09",), "QUERY_UNRESOLVED"),
    (("CTX_R03",),(),(), "QUERY_UNRESOLVED"),
    ((),("time",),(), "QUERY_UNRESOLVED"),
    ((),("recipient",),(), "QUERY_UNRESOLVED"),
    ((),(),(), "NOT_NEEDED"),
])
def test_no_questions_no_fetch(rules,fields,combinations,reason):
    r, _, agent = setup()
    out = review(agent,subject(*rules,missing_facts=fields,matched_combinations=combinations))
    assert not r.calls and out.reference_calls == 0
    assert out.reference_context.retrieval_trace.reason == reason


@pytest.mark.parametrize("change", ["scope_error","new_mode","clock_rollover"])
def test_scope_unavailable_and_midnight(change):
    r, _, agent = setup()
    def unavailable():
        raise ValueError("raw account 12345")
    if change == "scope_error":
        r.reference_scope = unavailable
    elif change == "new_mode":
        r.scope = r.scope.model_copy(update={"mode":"R2","vector_release":"vec","profile":"test"})
    else:
        days = iter((date(2026,12,19), date(2026,12,20)))
        agent.clock = lambda: next(days)
    ref = review(agent,subject("FIN_R05")).reference_context
    assert not ref.citations and "12345" not in str(ref)
    assert ref.status == ("NOT_CONFIGURED" if change=="new_mode" else "UNAVAILABLE")
    assert ref.retrieval_trace.subqueries == int(change=="clock_rollover")



@pytest.mark.parametrize("artifact", ["sources.jsonl","chunks.jsonl","manifest.json"])
def test_changed_release_files_fail_closed(tmp_path,artifact):
    origin = Path(__file__).resolve().parents[1]/"data/reference/kn_uts_vlc_v1"
    root = tmp_path/"release"
    copytree(origin,root)
    r = FusionKnowledgeRetriever(root,lambda *_: pytest.fail("Scope check queried SQL"))
    assert r.reference_scope().mode == "R0_FUSION"
    path = root/artifact
    path.write_bytes(path.read_bytes()+b"invalid")
    with pytest.raises(ValueError):
        r.reference_scope()


def test_runtime_keeps_legacy_default():
    from eng01.infrastructure.config import Settings
    assert Settings(_env_file=None).core_reference_plan is False
