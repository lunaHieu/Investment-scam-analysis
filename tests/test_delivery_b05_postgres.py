"""Real lexical lookup and versioned CORE checkpoint on isolated PostgreSQL."""
import os

import pytest
from fastapi.testclient import TestClient

from eng01.application import AgentKnowledgeService, reference_service
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from tests.test_core_021_http_confirmation import app_for
from tests.test_core_021_postgres import PATH, db, headers, owner_case
from tests.test_core_024_postgres import retriever
from tests.test_core_024_reference import reported

pytestmark = [pytest.mark.integration, pytest.mark.skipif(
    not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"), reason="Dedicated PostgreSQL runner required")]


def test_plan_postgres_restores_receipt_and_replay(db):
    admin, runtime = db
    row, token, _ = owner_case(admin)
    store = PostgresCoreSessionStore(runtime)
    service = reference_service(store, AgentKnowledgeService(retriever(runtime)), planned=True)
    url = f"{PATH}/{row['request_id']}/session"
    payload = {"expected_version": 0, "case_input": reported().model_dump(mode="json")}
    with TestClient(app_for(service)) as client:
        response = client.post(url, headers=headers(token,"plan"), json=payload)
        assert response.status_code == 200, response.text
        first = response.json()
    target = first["result"]["targets"][0]
    ref = target["reference_context"]
    trace = ref["retrieval_trace"]
    assert trace["scope"]["mode"] == "R0_FUSION"
    assert trace["scope"]["vector_release"] is None
    assert trace["subqueries"] == 2 and trace["logical_calls"] == 1
    assert trace["embedding_attempts"] == 0
    candidates = trace["queries"][0]["candidates"]
    assert 1 <= len(candidates) <= 5
    assert [c["rank"] for c in candidates] == list(range(1,len(candidates)+1))
    assert "consumer-37" in {c["chunk_id"] for c in ref["citations"]}
    assert target["pending_question_field"] == "source"
    with TestClient(app_for(reference_service(store))) as client:
        assert client.get(url+"/timeline",headers=headers(token)).json()["receipt"] == first
        assert client.post(url,headers=headers(token,"plan"),json=payload).json() == first
