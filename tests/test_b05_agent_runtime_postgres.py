"""Opt-in references flow through CORE with a real local encoder and test pgvector."""
import json
import os
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from eng01.application import AgentKnowledgeService, KnowledgeUnavailableError
from eng01.bootstrap import create_application
from eng01.application.core_reference_agent import planned_reference_factory
from eng01.application.core_reference_plan import B05_REFERENCE_VERSION
from eng01.contracts import KnowledgeQuestion, VectorIndexBundle
from eng01.infrastructure.knowledge_b05 import local_r2_reference
from eng01.infrastructure.knowledge_embeddings import LocalBgeProvider
from eng01.infrastructure.knowledge_index import PostgresVectorIndex
from scripts.evaluate_b05_block_c import ROOT, reviewed
from scripts.evaluate_b05_operations import warm_reference_latency
from scripts.score_b05_retrieval import digest
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_core_021_postgres import PATH, db, headers, owner_case
from tests.test_core_024_reference import reported
from tests.test_delivery_b05_queries import subject
from tests.test_delivery_b05_trace import review

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not os.getenv("ENG01_B05_AGENT_RUN") or not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),
        reason="Requires an isolated PostgreSQL instance and pinned local model",
    ),
]
AS_OF = date(2026, 4, 1)


@pytest.fixture
def runtime_reference(db):
    admin, runtime = db
    _, _, chunks, sources = reviewed()
    bundle_path = Path(os.environ["ENG01_B05_LOCAL_VECTORS"]) / "bundle.json"
    bundle = VectorIndexBundle.model_validate_json(bundle_path.read_text("utf8"))
    PostgresVectorIndex(admin).stage(bundle, prepared_by="b05-agent-closeout-test")
    encoder = LocalBgeProvider(Path(os.environ["ENG01_B05_LOCAL_PYTHON"]), Path(os.environ["ENG01_B05_ENCODER"]))
    reviewer = create_engine(os.environ["ENG01_VERIFY_TEST_REVIEWER_URL"], hide_parameters=True)
    try:
        rights = set(sources)
        retriever = local_r2_reference(
            runtime, chunks=chunks, sources=sources, rights=lambda: frozenset(rights),
            corpus_digest=digest(ROOT/"manifest.json"), bundle=bundle, encoder=encoder,
            index=PostgresVectorIndex(reviewer),
        )
        yield admin, retriever, encoder, rights
    finally:
        reviewer.dispose()
        encoder.close()


def test_r2_bootstrap_scoped_fallback_and_replay(runtime_reference, monkeypatch):
    admin, retriever, encoder, rights = runtime_reference
    monkeypatch.setenv("ENG01_CORE_SESSIONS", "true")
    monkeypatch.setenv("ENG01_CORE_REFERENCE_PLAN", "false")
    with pytest.raises(ValueError, match="opt-in"):
        create_application(core_reference_override=retriever)
    monkeypatch.setenv("ENG01_CORE_REFERENCE_PLAN", "true")
    clock = lambda: AS_OF

    def evaluated(client, request_id=None, token=None):
        if request_id is None:
            row, token, _ = owner_case(admin)
            request_id = row["request_id"]
        url = f"{PATH}/{request_id}/session"
        payload = {"expected_version": 0, "case_input": reported().model_dump(mode="json")}
        response = client.post(url, headers=headers(token, "b05-closeout"), json=payload)
        assert response.status_code == 200, response.text
        return response.json(), request_id, token

    with TestClient(create_application(core_reference_override=retriever, core_reference_clock=clock)) as client:
        first, request_id, access_token = evaluated(client)
        target = first["result"]["targets"][0]
        ref = target["reference_context"]
        trace = ref["retrieval_trace"]
        assert trace["scope"]["mode"] == trace["executed_mode"] == "R2"
        assert trace["scope"]["vector_release"] and trace["scope"]["profile"]
        assert trace["logical_calls"] == 1 and trace["embedding_attempts"] == trace["subqueries"], ref
        assert "consumer-37" in {c["chunk_id"] for c in ref["citations"]}
        assert ref["verification_status"] == "NOT_CASE_VERIFICATION"
        assert target["pending_question_field"] == "source"
        assert target["risk_maturity"] == "PROVISIONAL"
        rights.remove("consumer")
        current, _, _ = evaluated(client)
        assert "consumer-37" not in {c["chunk_id"] for c in current["result"]["targets"][0]["reference_context"]["citations"]}
        rights.add("consumer")

    live_encode = encoder.encode_query

    def offline(*args, **kwargs):
        raise ValueError("local encoder unavailable")
    monkeypatch.setattr(encoder, "encode_query", offline)
    with TestClient(create_application(core_reference_override=retriever, core_reference_clock=clock)) as client:
        replay, _, _ = evaluated(client, request_id, access_token)
        assert replay == first
        current, _, _ = evaluated(client)
        fallback = current["result"]["targets"][0]["reference_context"]["retrieval_trace"]
        assert fallback["scope"]["mode"] == "R2" and fallback["executed_mode"] == "R0_FTS"
        assert all(q["fallback_reason"] == "ENCODER_UNAVAILABLE" for q in fallback["queries"])
    question = "Tra nghĩa vụ cung cấp thông tin chi phí khi giao dịch từ xa."
    valid_query = live_encode(question)
    monkeypatch.setattr(encoder, "encode_query", lambda *a, **kw:
                        valid_query.model_copy(update={"profile_sha256": "0"*64}))
    with pytest.raises(KnowledgeUnavailableError, match="profile mismatch"):
        retriever.search(question, AS_OF)

    def revoke_during_encode(*args, **kwargs):
        rights.remove("consumer")
        return valid_query
    monkeypatch.setattr(encoder, "encode_query", revoke_during_encode)
    with pytest.raises(KnowledgeUnavailableError, match="rights changed"):
        retriever.search(question, AS_OF)
    rights.add("consumer")
    Path(os.environ["ENG01_B05_AGENT_RUN"]).write_text(json.dumps({
        "checks": ["R2_BOOTSTRAP", "SOURCE_REVOCATION", "CORE_REPLAY", "R0_FTS_FALLBACK",
                   "WRONG_QUERY_PROFILE", "REVOCATION_DURING_ENCODE"],
        "cold_reference_mode": trace["executed_mode"], "fallback_mode": fallback["executed_mode"],
    }, indent=2), "utf8")


def test_warm_agent_latency(runtime_reference, monkeypatch):
    output = os.getenv("ENG01_B05_AGENT_LATENCY")
    if not output:
        pytest.skip("Explicit path for the 300-query latency evidence")
    _, retriever, encoder, _ = runtime_reference
    _, gold, _, _ = reviewed()
    requests = tuple(
        KnowledgeQuestion(question=row["question"], as_of=date.fromisoformat(row["as_of"]))
        for row in gold.values() if row["split"] == "validation"
    )
    service = AgentKnowledgeService(retriever)
    report = {"live_encode": warm_reference_latency(service, requests)}
    encoded = {req.question: encoder.encode_query(req.question) for req in requests}
    monkeypatch.setattr(encoder, "encode_query", lambda q, **kw: encoded[q])
    report["query_vector_cache"] = warm_reference_latency(service, requests)
    report["scope"] = "AGENT_KNOWLEDGE_USE_CASE_WITH_REAL_POSTGRESQL"
    Path(output).write_text(json.dumps(report, indent=2), "utf8")
    assert all(report[mode]["requests"] == 300 for mode in ("live_encode", "query_vector_cache"))


def test_warm_multi_query_core_reference(runtime_reference):
    output = os.getenv("ENG01_B05_CORE_LATENCY")
    if not output:
        pytest.skip("Explicit path for the 300-lookup multi-query CORE evidence")
    _, retriever, _, _ = runtime_reference
    factory = planned_reference_factory(
        AgentKnowledgeService(retriever), clock=lambda: AS_OF, version=B05_REFERENCE_VERSION,
    )
    case = _c01_case()

    class CoreReferenceLookup:
        def execute_with_trace(self, rules):
            session = factory(case.case_id, "synthetic-owner")
            session.last_case_input = case
            ref = review(session.agent_port, subject(*rules)).reference_context
            if ref.status == "UNAVAILABLE":
                raise KnowledgeUnavailableError("CORE reference unavailable")
            trace = ref.retrieval_trace
            assert trace.logical_calls == 1
            assert trace.subqueries == trace.planned_queries == 2
            return SimpleNamespace(executed_mode=trace.executed_mode, embedding_attempted=bool(trace.embedding_attempts))

    report = warm_reference_latency(
        CoreReferenceLookup(),
        (("FIN_R05", "FIN_R03"), ("FIN_R05", "FIN_R01"), ("FIN_R03", "FIN_R01")),
    )
    report["queries_per_lookup"] = 2
    report["scope"] = "CORE_PLANNED_REFERENCE_AGENT_WITH_LIVE_LOCAL_ENCODING"
    Path(output).write_text(json.dumps(report, indent=2), "utf8")
    assert report["requests"] == 300
