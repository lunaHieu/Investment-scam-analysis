"""B05 adapter on a real isolated PostgreSQL with pgvector."""
from datetime import date
from math import sqrt
import json
import os
from pathlib import Path
from uuid import uuid4

import pytest

from eng01.application import AgentKnowledgeService, build_vector_index, reference_service
from eng01.contracts import CoreEvaluate, EmbeddingQuery
from eng01.infrastructure.knowledge_b05 import B05Retrieval, Hit, PinnedCosine
from eng01.infrastructure.knowledge_index import PostgresVectorIndex
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from scripts.evaluate_b05_block_c import benchmark, reviewed, validation_lock
from tests.test_core_021_postgres import db, owner_case
from tests.test_core_024_reference import reported
from tests.test_delivery_b04 import Encoder, document, profile

pytestmark = [pytest.mark.integration,pytest.mark.skipif(
    not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),reason="Dedicated PostgreSQL runner required")]


def test_locked_corpus_lexical_agent_and_rights(db):
    admin,runtime = db
    manifest,_,chunks,sources = reviewed()
    allowed = frozenset(sources)
    adapter = B05Retrieval(runtime,chunks=chunks,sources=sources,rights=lambda:allowed,
                           mode="R0_FTS",corpus_digest="a"*64)
    day = date(2026,4,1)
    question = "Giá mua lại chứng chỉ quỹ mở khấu trừ giá dịch vụ"
    ranked,_ = adapter.evaluate(question,day)
    assert "fund-34-3" in {h.chunk_id for h in ranked}
    early,_ = adapter.evaluate(question,date(2026,2,11))
    assert not any(h.chunk_id.startswith("fund-") for h in early)
    before = adapter.reference_scope()
    allowed = allowed-{"fund04"}
    after = adapter.reference_scope()
    assert before.rights_digest!=after.rights_digest
    ranked,_ = adapter.evaluate(question,day)
    assert not any(h.chunk_id.startswith("fund-") for h in ranked)
    store = PostgresCoreSessionStore(runtime)
    row, token, _ = owner_case(admin)
    case_id = str(row["request_id"])
    service = reference_service(store,AgentKnowledgeService(adapter),planned=True)
    payload = CoreEvaluate(expected_version=0,case_input=reported())
    receipt = service.execute("EVALUATE",case_id,token,"run",payload)
    ref = receipt.result.targets[0].reference_context
    assert ref.verification_status=="NOT_CASE_VERIFICATION"
    assert ref.retrieval_trace.scope.corpus_release==manifest["release"]
    assert ref.retrieval_trace.executed_mode=="R0_FTS"
    assert ref.retrieval_trace.logical_calls==1
    assert receipt.result.targets[0].pending_question_field=="source"
    resumed = reference_service(store,planned=True)
    assert resumed.execute("READ",case_id,token)==receipt
    assert resumed.execute("EVALUATE",case_id,token,"run",payload)==receipt


def test_pgvector_exact_r2_and_r3_pool_on_control_vectors(db):
    admin,_ = db
    _,_,full,sources = reviewed()
    chunks = {key:full[key] for key in ("fund-34-3","consumer-37","electronic-11")}
    p = profile(run_namespace="b05-c-pg-control")
    docs = tuple(document(chunk_id=key,source_id=c["source_id"],text=c["retrieval_text"],
                          official_locator=c["official_locator"],effective_from=c["effective_from"],
                          corpus_release="kn-b05-block-b-v2") for key,c in chunks.items())
    vecs = ((1.,0.),(0.6,0.8),(0.,1.))
    bundle = build_vector_index("b05-c-"+uuid4().hex,p,docs,Encoder(p,vecs))
    index=PostgresVectorIndex(admin)
    index.stage(bundle,prepared_by="b05-c-control")
    query = EmbeddingQuery.from_vector(p,(1/sqrt(2),1/sqrt(2)))
    encoder = PinnedCosine(index,bundle,chunks,lambda q,deadline:query)
    args = dict(chunks=chunks,sources=sources,rights=lambda:frozenset(sources),
                corpus_digest="a"*64,dense=encoder,vector_release=bundle.release_id,profile=p.digest())
    day = date(2026,4,1)
    text = "Giá mua lại quỹ mở và cách công bố chi phí"
    r1,_=B05Retrieval(admin,mode="R1",**args).evaluate(text,day)
    assert r1[0].chunk_id=="consumer-37" and r1[0].score==pytest.approx(1.4/sqrt(2))
    r2,_=B05Retrieval(admin,mode="R2",**args).evaluate(text,day)
    def reverse(q,pool,until):
        return [Hit(key,float(i)) for i,(key,_) in enumerate(pool)]
    r3,_=B05Retrieval(admin,mode="R3",rerank=reverse,**args).evaluate(text,day)
    assert [r.chunk_id for r in r3]==[r.chunk_id for r in reversed(r2)]
    earlier,_=B05Retrieval(admin,mode="R1",**args).evaluate(text,date(2026,2,11))
    assert "fund-34-3" not in {h.chunk_id for h in earlier}


def test_b05_validation_or_frozen_confirmation(db):
    _,runtime = db
    output = os.getenv("ENG01_B05_REPORT")
    if not output:
        pytest.skip("Explicit B05 experiment output required")
    stage = os.getenv("ENG01_B05_STAGE")
    if stage == "validation":
        result = validation_lock(runtime,Path(output))
        assert set(result["modes"])=={"R0_FUSION","R0_FTS"}
    elif stage == "confirmation":
        policy_path = Path(__file__).resolve().parents[1]/"tests/fixtures/delivery_b05_c/lexical_policy.json"
        result = benchmark(runtime,Path(output),locked_policy=json.loads(policy_path.read_text("utf8")))
        assert result["rights"]["gemini_calls"]==0
        assert len(result["modes"]["R0_FTS"]["confirmation"]["cases"])==34
    else:
        pytest.fail("Select validation or confirmation")
