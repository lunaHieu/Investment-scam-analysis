"""Reference-only scope, cache invalidation and legacy compatibility."""
from datetime import date
from dataclasses import replace

import pytest

from eng01.application import AgentKnowledgeService
from eng01.application.core_reference_agent import planned_reference_factory, reference_service
from eng01.contracts import CoreEvaluate, RetrievalScope, RetrievalTrace
from tests.test_core_021_service import Store
from tests.test_core_024_reference import Retriever, reported, start
from tests.test_delivery_b05_queries import subject
from tests.test_core_020_b2_b3 import _c01_case


class ScopedRetriever(Retriever):
    scope = RetrievalScope(corpus_release="kn-uts-vlc-v1", mode="R0_FUSION",
                           corpus_digest="a"*64, rights_digest="b"*64, policy_digest="c"*64)

    def reference_scope(self):
        return self.scope


def review(agent, t, snapshot="snap"):
    return agent.review(t, provisional_level=t.rb_level, fusion_output=None, kn_output=None,
                        asked_fields=frozenset(), turns_remaining=1, snapshot_hash=snapshot)


def setup(kind="found"):
    r = ScopedRetriever(kind)
    s = planned_reference_factory(AgentKnowledgeService(r))("case", "owner")
    s.last_case_input = _c01_case()
    s.agent_port.clock = lambda: date(2026, 12, 19)
    return r, s, s.agent_port


@pytest.mark.parametrize("kind,status", [
    ("found","FOUND"), ("partial","PARTIAL"), ("empty","EMPTY"), ("error","UNAVAILABLE"),
    ("future","UNAVAILABLE"), ("unsafe","UNAVAILABLE"), ("orphan","UNAVAILABLE"),
    ("release","UNAVAILABLE"),
])
def test_reads_and_fails_closed(kind,status):
    r, _, agent = setup(kind)
    out = review(agent, subject("FIN_R05"))
    ref = out.reference_context
    assert ref.status == status and ref.verification_status == "NOT_CASE_VERIFICATION"
    assert out.reference_calls == ref.retrieval_trace.subqueries == 1
    assert ref.retrieval_trace.embedding_attempts == 0
    assert "SECRET" not in str(ref)
    again = review(agent, subject("FIN_R05")).reference_context
    assert len(r.calls) == (2 if status == "UNAVAILABLE" else 1)
    assert again.retrieval_trace.cache_hit == (status != "UNAVAILABLE")


@pytest.mark.parametrize("change", ["owner_id","case_id","revision","fact_version", "snapshot",
                                     "date","rights_digest","policy_digest","corpus_digest","query"])
def test_change_invalidates_cache(change):
    r, s, agent = setup()
    t = subject("FIN_R05")
    review(agent,t)
    if change in {"owner_id","case_id","revision","fact_version"}:
        setattr(s,change, "other" if change.endswith("_id") else 2)
    elif change.endswith("_digest"):
        r.scope = r.scope.model_copy(update={change:"d"*64})
    elif change == "date":
        agent.clock = lambda: date(2026, 12, 20)
    elif change == "query":
        t = subject("FIN_R02")
    out = review(agent,t,"new" if change=="snapshot" else "snap")
    assert len(r.calls) == 2 and out.reference_calls == 1


def test_three_queries_are_one_lookup():
    r, _, agent = setup()
    out = review(agent,subject("FIN_R05","FIN_R01","FIN_R03"))
    trace = out.reference_context.retrieval_trace
    assert trace.subqueries == trace.planned_queries == len(r.calls) == 3
    assert trace.logical_calls == out.reference_calls == 1
    assert len(out.reference_context.citations) == 1


@pytest.mark.parametrize("field,value", [
    ("mode","R2"), ("vector_release","dense-a"), ("rights_digest","missing"),
])
def test_scope_contract_rejects_mismatches(field,value):
    with pytest.raises(ValueError):
        RetrievalScope.model_validate(ScopedRetriever.scope.model_dump() | {field:value})


@pytest.mark.parametrize("updates", [
    dict(subqueries=1), dict(cache_hit=True,logical_calls=1), dict(planned_queries=4),
    dict(embedding_attempts=1), dict(unresolved_intents=("private token",)),
])
def test_trace_contract_rejects_impossible_counts(updates):
    with pytest.raises(ValueError):
        RetrievalTrace(elapsed_ms=0, **updates)


@pytest.mark.parametrize("changed", ["source","revision"])
def test_drops_result_if_binding_changes_during_search(changed):
    r, s, agent = setup()
    search = r.search

    def changing(*args):
        result = search(*args)
        if changed == "revision":
            s.fact_version += 1
        else:
            r.scope = r.scope.model_copy(update={"rights_digest":"e"*64})
        return result

    r.search = changing
    ref = review(agent,subject("FIN_R05")).reference_context
    assert ref.status == "UNAVAILABLE" and not ref.citations
    assert ref.retrieval_trace.reason == ("STALE_SNAPSHOT" if changed=="revision" else "SCOPE_CHANGED")


def test_restore_and_replay_keep_legacy_payload():
    store, _, _, old = start()
    r = ScopedRetriever()
    newer = reference_service(store,AgentKnowledgeService(r),planned=True)
    assert newer.execute("READ","req","token") == old
    payload = CoreEvaluate(expected_version=0,case_input=reported())
    assert newer.execute("EVALUATE","req","token","s",payload) == old
    assert not r.calls
    assert "retrieval_trace" not in old.result.targets[0].reference_context.model_dump()


def test_planned_path_preserves_core_decision_after_restart():
    _, _, _, legacy = start()
    store, r = Store(), ScopedRetriever()
    payload = CoreEvaluate(expected_version=0,case_input=reported())
    first = reference_service(store,AgentKnowledgeService(r),planned=True).execute(
        "EVALUATE","req","token","s",payload)
    target = first.result.targets[0]
    assert target.reference_context.retrieval_trace.logical_calls == 1
    baseline = legacy.result.targets[0]
    for key in ("risk_level","rb_score","risk_maturity","gates","pending_question_field"):
        assert getattr(target,key) == getattr(baseline,key)
    assert target.reference_context.verification_status == "NOT_CASE_VERIFICATION"
    resumed = reference_service(store,planned=True)
    assert resumed.execute("READ","req","token") == first
    assert resumed.execute("EVALUATE","req","token","s",payload) == first
