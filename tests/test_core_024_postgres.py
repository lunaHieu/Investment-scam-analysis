"""Actual fusion release and SQLAlchemy/psycopg, plus CORE checkpoint/HTTP."""
import os,json,importlib.util
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from eng01.application import AgentKnowledgeService,reference_service
from eng01.infrastructure.knowledge_preview import FusionKnowledgeRetriever
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from tests.test_core_021_postgres import db,owner_case,headers,PATH
from tests.test_core_021_http_confirmation import app_for
from tests.test_core_024_reference import reported

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),reason="Dedicated CORE PostgreSQL runner")]
ROOT=Path(__file__).resolve().parents[1]
def retriever(runtime):
    def query(statement,documents,queries):
        with runtime.begin() as conn:
            conn.exec_driver_sql("SET LOCAL statement_timeout='5s'")
            return conn.execute(text(statement),{"documents":documents,"queries":queries}).scalar_one()
    return FusionKnowledgeRetriever(ROOT/"data/reference/kn_uts_vlc_v1",query)

def test_actual_fusion_reference_persists_without_filling_source_or_mutating_on_read(db):
    admin,runtime=db;row,token,owner=owner_case(admin);other,wrong,other_owner=owner_case(admin)
    kb=AgentKnowledgeService(retriever(runtime));service=reference_service(PostgresCoreSessionStore(runtime),kb)
    url=f"{PATH}/{row['request_id']}/session"
    with TestClient(app_for(service)) as c:
        first=c.post(url,headers=headers(token,"s"),json={"expected_version":0,"case_input":reported().model_dump(mode="json")})
        assert first.status_code==200,first.text
        body=first.json();t=body["result"]["targets"][0];ref=t["reference_context"]
        assert ref["status"]=="FOUND",ref
        assert "consumer-37" in {x["chunk_id"] for x in ref["citations"]}
        assert t["pending_question_field"]=="source" and t["gates"]["D"]["status"]=="FAIL"
        assert c.get(url+"/timeline",headers=headers(wrong)).status_code==404
    class NoReadLookup:
        def execute(self,*a):raise AssertionError("READ must never query KN")
    resumed=reference_service(PostgresCoreSessionStore(runtime),NoReadLookup())
    with TestClient(app_for(resumed)) as c:
        assert c.get(url+"/timeline",headers=headers(token)).json()["receipt"]==body
        assert c.post(url,headers=headers(token,"s"),json={"expected_version":0,"case_input":reported().model_dump(mode="json")}).json()==body
    with admin.connect() as conn:
        snap=conn.execute(text("SELECT snapshot FROM core_sessions WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()
        assert snap["context"]["config"]["ml_enabled"] is False
        assert snap["context"]["config"]["agent_version"]=="core-context-kn-1"
        assert conn.execute(text("SELECT count(*) FROM core_commands WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()==1
        refs=snap["state"]["last_result"]["targets"][0]["reference_context"]
        assert refs==ref and refs["verification_status"]=="NOT_CASE_VERIFICATION"

def test_previous_locked32_agent_retrieval_regression(db):
    import sys
    # Existing replay module imports its sibling; no provider mocks or changes to retrieval.
    scripts=str(ROOT/"scripts")
    sys.path.insert(0,scripts)
    try:
        import evaluate_agent_knowledge as evaluator
        kb=retriever(db[1])
        result=evaluator.evaluate(kb.run_query)
        assert result["metrics"]["questions"]==32
        assert result["metrics"]["complete"]==24
        assert result["metrics"]["recognized_no_evidence"]==8
        assert result["metrics"]["outside_retrieval_citations"]==0
        assert result["residual_case_ids"]==[]
        output=ROOT/"reports/local/core024";output.mkdir(parents=True,exist_ok=True)
        (output/"kn32.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    finally:sys.path.remove(scripts)
