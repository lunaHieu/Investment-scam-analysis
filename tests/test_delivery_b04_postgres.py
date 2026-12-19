"""B04 index on the migrated real PG/pgvector schema; never user's database."""
import os,json
from datetime import date
import pytest
from sqlalchemy import text
from tests.test_core_021_postgres import db
from tests.test_delivery_b04 import profile,document,Encoder
from eng01.application import build_vector_index
from eng01.contracts import EmbeddingQuery

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),
             reason="Dedicated CORE PostgreSQL runner required")]

def store(engine):
    from eng01.infrastructure.knowledge_index import PostgresVectorIndex
    return PostgresVectorIndex(engine)

def candidate(name=None):
    from uuid import uuid4
    name=name or "b04-"+uuid4().hex
    p=profile()
    return build_vector_index(name,p,(document(),document(chunk_id="d2",source_id="s2",effective_from="2027-01-01")),
                              Encoder(p,((1.0,0.0),(0.0,1.0))))

def test_draft_roundtrip_profile_and_rights_filter(db):
    admin,runtime=db;b=candidate()
    index=store(admin);index.stage(b,prepared_by="preparer")
    assert store(runtime).search(b,query(b),as_of=date(2026,12,15),allowed_sources=frozenset({"s1","s2"}))==()
    with pytest.raises(ValueError):
        store(runtime).search(b,query(b),as_of=date(2026,12,15),allowed_sources=frozenset({"s1","s2"}),preview=True)
    rows=index.search(b,query(b),as_of=date(2026,12,15),allowed_sources=frozenset({"s1","s2"}),preview=True)
    assert rows[0]["chunk_id"]=="d1" and rows[0]["cosine"]==pytest.approx(1.)
    assert rows[0]["document"].official_locator=="Điều 1"
    assert index.search(b,query(b),as_of=date(2026,12,15),allowed_sources=frozenset(),preview=True)==()
    with pytest.raises(Exception):store(runtime).stage(candidate("forbidden"),prepared_by="client")

def query(bundle,values=(1.,0.)):
    return EmbeddingQuery.from_vector(bundle.profile,values)


def publish(engine,b,actor="reviewer"):
    with engine.begin() as c:
        digest=c.execute(text("SELECT eng01_release_digest(:v)"),{"v":b.release_id}).scalar_one()
        c.execute(text("SELECT eng01_publish_knowledge(:v,:a,:h)"),{"v":b.release_id,"a":actor,"h":digest})

def test_publish_rollback_and_revoked_source_never_return(db):
    admin,runtime=db;idx=store(admin);old=candidate("b04-old");new=candidate("b04-new")
    for b in (old,new):idx.stage(b,prepared_by="preparer");publish(admin,b)
    args=dict(as_of=date(2026,12,15),allowed_sources=frozenset({"s1"}))
    assert store(runtime).search(old,query(old),**args)==()
    assert store(runtime).search(new,query(new),**args)
    assert store(runtime).search(new,query(new),**{**args,"allowed_sources":frozenset()})==()
    with admin.begin() as c:
        h=c.execute(text("SELECT eng01_release_digest(:v)"),{"v":old.release_id}).scalar_one()
        c.execute(text("SELECT eng01_rollback_knowledge(:v,'reviewer',:h)"),{"v":old.release_id,"h":h})
    assert store(runtime).search(old,query(old),**args)
    assert store(runtime).search(new,query(new),**args)==()

def test_tampered_bundle_or_persisted_content_rejected(db):
    admin,_=db;b=candidate();idx=store(admin);idx.stage(b,prepared_by="preparer")
    args=dict(as_of=date(2026,12,15),allowed_sources=frozenset({"s1"}),preview=True)
    changed=b.model_copy(update={"profile_sha256":"f"*64})
    with pytest.raises(ValueError):idx.search(changed,query(changed),**args)
    with admin.begin() as c:
        c.execute(text("UPDATE knowledge_base SET title='changed' WHERE kb_version=:v"),{"v":b.release_id})
    with pytest.raises(ValueError):idx.search(b,query(b),**args)


@pytest.mark.parametrize("provider",["bge","gemini"])
def test_actual_encoder_vectors_roundtrip_and_independent_cosine(db,provider):
    import math
    from pathlib import Path
    from hashlib import sha256
    from eng01.contracts import VectorIndexBundle
    base=os.getenv("ENG01_B04_"+provider.upper()+"_RUN")
    if not base:pytest.skip("Real "+provider+" encoder artifacts required; synthetic vectors are not qualification")
    path=Path(base);b=VectorIndexBundle.model_validate_json((path/"bundle.json").read_text(encoding="utf8"))
    r=json.loads((path/"report.json").read_text(encoding="utf8"))
    assert b.digest()==r["bundle_sha256"] and b.profile.digest()==r["profile_sha256"]
    raw_queries=json.loads((path/"queries.json").read_text(encoding="utf8"))
    if r.get("queries_format")=="embedding-query.1":
        queries=[EmbeddingQuery.model_validate(q) for q in raw_queries]
    else:
        # Legacy data predates query DTO: verify each value against its pinned checkpoint.
        checkpoint=json.loads((path/"checkpoint.json").read_text(encoding="utf8"))
        assert checkpoint["profile"]==b.profile.model_dump(mode="json")
        available={tuple(v) for k,v in checkpoint["vectors"].items() if k.startswith("query:")}
        assert all(tuple(v) in available for v in raw_queries)
        queries=[EmbeddingQuery.from_vector(b.profile,v) for v in raw_queries]
    admin,runtime=db;idx=store(admin)
    # Candidate ID comes from immutable artifact; no model/profile relabelling for test.
    idx.stage(b,prepared_by="offline-preparer")
    allowed=frozenset(d.source_id for d in b.documents)
    hits=idx.search(b,queries[0],as_of=date(2026,12,15),allowed_sources=allowed,preview=True)
    manual=sorted(((d.chunk_id,math.fsum(a*c for a,c in zip(v,queries[0].values,strict=True)))
                   for d,v in zip(b.documents,b.vectors,strict=True)),key=lambda x:(-x[1],x[0]))
    assert [h["chunk_id"] for h in hits]==[x[0] for x in manual]
    assert max(abs(h["cosine"]-v[1]) for h,v in zip(hits,manual,strict=True))<1e-6
    assert hits[0]["document"].official_url.startswith("https://")
    assert store(runtime).search(b,queries[0],as_of=date(2026,12,15),allowed_sources=allowed)==()


@pytest.mark.parametrize("change",[{"revision":"r-other"},{"query_prefix":"different task"},
                                  {"tokenizer_revision":"tokenizer-other"},{"run_namespace":"other-run"}])
def test_same_dimension_foreign_query_rejected_on_real_pg(db,change):
    b=candidate();index=store(db[0]);index.stage(b,prepared_by="preparer")
    other=b.profile.model_copy(update=change)
    foreign=EmbeddingQuery.from_vector(other,(1.,0.))
    with pytest.raises(ValueError,match="profile mismatch"):
        index.search(b,foreign,as_of=date(2026,12,15),allowed_sources=frozenset({"s1"}),preview=True)
    assert index.search(b,query(b),as_of=date(2026,12,15),
                        allowed_sources=frozenset({"s1"}),preview=True)[0]["chunk_id"]=="d1"
