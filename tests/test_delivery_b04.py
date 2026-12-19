"""B04 contracts, vector integrity, and provider boundaries."""
import json,math
from datetime import date
import pytest
import eng01.contracts as contracts
import eng01.application as app

def symbols():
    for name in ("EmbeddingProfile","EmbeddingDocument","VectorIndexBundle"):
        assert hasattr(contracts,name),name+" not implemented"
    assert hasattr(app,"build_vector_index")
    return contracts.EmbeddingProfile,contracts.EmbeddingDocument,contracts.VectorIndexBundle

def profile(**kw):
    P,_,_=symbols()
    return P(provider="LOCAL",model="test",revision="r1",tokenizer_revision="r1",
             dimension=2,pooling="CLS",**kw)

def document(**kw):
    _,D,_=symbols()
    data=dict(chunk_id="d1",source_id="s1",title="Điều 1",text="Điều kiện và ngoại lệ phải được giữ.",
              official_url="https://vanban.chinhphu.vn/test",official_locator="Điều 1",
              rights_basis="PUBLIC_LEGAL_REFERENCE_INTERNAL",checked_on="2026-12-15",
              effective_from="2020-01-01",corpus_release="public-v1",text_kind="EDITORIAL_SUMMARY")
    data.update(kw)
    return D(**data)

class Encoder:
    def __init__(self,p,rows=((1.0,0.0),)):self.profile=p;self.rows=rows;self.calls=0
    def encode_documents(self,docs):
        self.calls+=1;return self.rows
    def encode_query(self,text):return (1.0,0.0)

def test_profile_changes_require_new_release():
    p=profile()
    for key,value in dict(revision="r2",tokenizer_revision="r2",pooling="MEAN",dimension=3,
                          document_prefix="prefix ",query_prefix="query ",max_document_tokens=256).items():
        changed=type(p).model_validate({**p.model_dump(),key:value})
        assert p.digest()!=changed.digest()

@pytest.mark.parametrize("row",[(1.0,), (math.nan,0.0),(math.inf,0.0),(0.0,0.0),(2.0,0.0),(True,0.0)])
def test_bad_vectors_reject_before_release(row):
    p=profile();symbols()
    with pytest.raises(ValueError):
        app.build_vector_index("candidate",p,(document(),),Encoder(p,(row,)))

def test_complete_document_metadata_and_draft_preserved():
    p=profile();bundle=app.build_vector_index("candidate",p,(document(),),Encoder(p))
    assert bundle.profile_sha256==p.digest()
    assert bundle.documents[0].text==document().text
    assert bundle.documents[0].text_kind=="EDITORIAL_SUMMARY"
    assert bundle.digest()==type(bundle).model_validate_json(bundle.model_dump_json()).digest()

def test_profile_mismatch_and_private_case_are_rejected_before_encode():
    p=profile();e=Encoder(p)
    with pytest.raises(ValueError):app.build_vector_index("x",p.model_copy(update={"revision":"r2"}),(document(),),e)
    from tests.test_core_024_reference import reported
    with pytest.raises((TypeError,ValueError)):app.build_vector_index("x",p,(reported(),),e)
    assert e.calls==0

@pytest.mark.parametrize("changes",[{"official_locator":""},{"rights_basis":""},{"effective_until":"2019-01-01"},
                                   {"origin":"PRIVATE_CASE"},{"text_sha256":"f"*64}])
def test_bad_rights_dates_or_content_hash_rejected(changes):
    with pytest.raises(ValueError):document(**changes)

def test_no_duplicate_chunks_or_deduplicated_partial_gold():
    p=profile()
    with pytest.raises(ValueError):app.build_vector_index("x",p,(document(),document()),Encoder(p,((1.,0.),(1.,0.))))

def test_gemini_uses_individual_embed_requests_without_task_type_and_redacts_errors():
    from eng01.infrastructure import knowledge_embeddings as m
    p=m.gemini_profile()
    calls=[]
    def send(payload,headers):
        calls.append((payload,headers))
        return {"embedding":{"values":[1.0]+[0.0]*(p.dimension-1)}}
    provider=m.GeminiEmbeddingProvider("canary-secret",send=send)
    rows=provider.encode_documents((document(),document(chunk_id="d2")))
    assert len(calls)==len(rows)==2
    assert all("taskType" not in x[0] and len(x[0]["content"]["parts"])==1 for x in calls)
    provider.encode_query("nghĩa vụ thông tin")
    assert calls[-1][0]["content"]["parts"][0]["text"].startswith("task: search result | query:")
    assert all("canary-secret" not in json.dumps(x[0]) for x in calls)
    def error(*args):raise RuntimeError("canary-secret private payload")
    bad=m.GeminiEmbeddingProvider("canary-secret",send=error)
    with pytest.raises(ValueError) as exc:bad.encode_query("public question")
    assert "canary-secret" not in str(exc.value) and "private payload" not in str(exc.value)

def test_corpus_hashes_and_editorial_kind_retained():
    from eng01.infrastructure import knowledge_embeddings as m
    docs=m.load_public_corpus()
    assert len(docs)==26
    assert all(d.origin=="PUBLIC_KN" and d.rights_basis and d.official_locator for d in docs)

def test_budget_rejection_does_not_make_api_call():
    from eng01.infrastructure import knowledge_embeddings as m
    calls=[]
    provider=m.GeminiEmbeddingProvider("secret",max_calls=0,send=lambda *args:calls.append(args))
    with pytest.raises(ValueError):provider.encode_query("public question")
    assert calls==[]


def test_corpus_integrity_rejects_modified_summary(tmp_path):
    from eng01.infrastructure.knowledge_embeddings import load_public_corpus
    root=__import__("pathlib").Path(__file__).resolve().parents[1]/"data/reference/kn_uts_vlc_v1"
    for name in ("manifest.json","chunks.jsonl","sources.jsonl"):
        (tmp_path/name).write_bytes((root/name).read_bytes())
    with (tmp_path/"chunks.jsonl").open("ab") as stream:stream.write(b" ")
    with pytest.raises(ValueError):load_public_corpus(tmp_path)

def test_wrong_vector_count_and_mixed_corpus_fail_closed():
    p=profile()
    with pytest.raises(ValueError):app.build_vector_index("x",p,(document(),),Encoder(p,()))
    with pytest.raises(ValueError):app.build_vector_index("x",p,
        (document(),document(chunk_id="d2",corpus_release="other")),
        Encoder(p,((1.,0.),(1.,0.))))

def test_bundle_model_copy_cannot_forge_profile_or_content():
    p=profile();b=app.build_vector_index("x",p,(document(),),Encoder(p))
    _,_,B=symbols()
    for forged in (b.model_copy(update={"profile_sha256":"f"*64}),
                   b.model_copy(update={"documents":(document(text="Changed condition"),)})):
        with pytest.raises(ValueError):B.model_validate(forged.model_dump(mode="json"))

def test_http_error_code_does_not_include_private_response():
    from urllib.error import HTTPError
    from eng01.infrastructure.knowledge_embeddings import GeminiEmbeddingProvider
    def error(*args):raise HTTPError("https://example.invalid/private",429,"canary-secret",{},None)
    e=GeminiEmbeddingProvider("canary-secret",send=error)
    with pytest.raises(ValueError) as exc:e.encode_query("public")
    assert str(exc.value)=="Embedding provider HTTP 429"

def test_lock_is_unchanged():
    from pathlib import Path
    from hashlib import sha256
    root=Path(__file__).resolve().parents[1]
    lock=json.loads((root/"tests/fixtures/delivery_b04/lock.json").read_text(encoding="utf8"))
    for path,digest in lock["files"].items():
        assert sha256((root/path).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==digest


def test_interrupted_run_resumes_only_same_profile_and_inputs(tmp_path):
    from eng01.infrastructure.knowledge_embeddings import EmbeddingRunCache
    p=profile();path=tmp_path/"cache.json";calls=[]
    c=EmbeddingRunCache(path,p,"a"*64)
    assert c.get_or_encode("doc-1",lambda:(calls.append(1) or (1.,0.)))==(1.,0.)
    c.close()
    resumed=EmbeddingRunCache(path,p,"a"*64,resume=True)
    assert resumed.get_or_encode("doc-1",lambda:pytest.fail("must reuse checked vector"))==(1.,0.)
    assert calls==[1]
    resumed.close()
    for changed,inputs in ((p.model_copy(update={"revision":"r2"}),"a"*64),(p,"b"*64)):
        with pytest.raises(ValueError):EmbeddingRunCache(path,changed,inputs,resume=True)
    with pytest.raises(ValueError):resumed.check_canary((0.,1.),baseline=(1.,0.))

def test_provider_profile_cannot_be_reassigned():
    from eng01.infrastructure.knowledge_embeddings import GeminiEmbeddingProvider
    e=GeminiEmbeddingProvider("secret",send=lambda *a:None)
    with pytest.raises(AttributeError):e.profile=profile()


def test_budget_reservation_is_persisted_before_interruption(tmp_path):
    from eng01.infrastructure.knowledge_embeddings import GeminiEmbeddingProvider,EmbeddingRunCache
    events=[]
    e=GeminiEmbeddingProvider("secret",send=lambda *a:(_ for _ in ()).throw(KeyboardInterrupt()),
                              reserve=lambda calls,bytes_:events.append((calls,bytes_)))
    with pytest.raises(KeyboardInterrupt):e.encode_query("public")
    assert events==[(1,len((e.profile.query_prefix+"public").encode()))]

def test_local_timeout_closes_provider_and_never_consumes_late_response():
    import queue
    from eng01.infrastructure.knowledge_embeddings import LocalBgeProvider
    class Late:
        calls=0
        def get(self,timeout):
            self.calls+=1
            if self.calls==1:raise queue.Empty()
            return json.dumps({"vectors":[[1.,0.]]})
    p=LocalBgeProvider.__new__(LocalBgeProvider);p._queue=Late();p._broken=False
    closed=[]
    def close():p._broken=True;closed.append(True)
    p.close=close
    with pytest.raises(ValueError):p._receive()
    with pytest.raises(ValueError):p._receive()
    assert closed and p._queue.calls==1

def test_local_inventory_anchor_rejects_relabelled_config_and_extra_weights(tmp_path,monkeypatch):
    from scripts import bge_encoder_worker as w
    from hashlib import sha256
    root=tmp_path/"model";root.mkdir()
    payload={"pytorch_model.bin":b"unit-only-weights","config.json":b"original"}
    expected={"revision":"5617a9f61b028005a4858fdac845db406aefb181","files":{}}
    for name,data in payload.items():
        (root/name).write_bytes(data)
        expected["files"][name]={"bytes":len(data),"sha256":sha256(data).hexdigest()}
    anchor=tmp_path/"pinned.json";anchor.write_text(json.dumps(expected),encoding="utf8")
    monkeypatch.setattr(w,"PINNED_PATH",anchor)
    monkeypatch.setattr(w,"WEIGHT_SHA",expected["files"]["pytorch_model.bin"]["sha256"])
    (root/"approved-files.json").write_text(json.dumps(expected),encoding="utf8")
    w.verify_model_files(root)
    (root/"config.json").write_bytes(b"changed")
    altered=json.loads(json.dumps(expected));altered["files"]["config.json"]={"bytes":7,"sha256":sha256(b"changed").hexdigest()}
    (root/"approved-files.json").write_text(json.dumps(altered),encoding="utf8")
    with pytest.raises(ValueError):w.verify_model_files(root)
    (root/"config.json").write_bytes(b"original")
    (root/"approved-files.json").write_text(json.dumps(expected),encoding="utf8")
    (root/"model.safetensors").write_bytes(b"unlisted")
    with pytest.raises(ValueError):w.verify_model_files(root)


def test_cli_interruption_keeps_reserved_budget_and_partial_vectors(tmp_path,monkeypatch):
    import sys
    from scripts import build_kn_index as cli
    from eng01.infrastructure.knowledge_embeddings import GeminiEmbeddingProvider
    sent=[]
    def send(*args):
        sent.append(True)
        if len(sent)==3:raise KeyboardInterrupt()
        return {"embedding":{"values":[1.]+[0.]*767}}
    class FakeGemini(GeminiEmbeddingProvider):
        def __init__(self,key,**kwargs):super().__init__(key,send=send,**kwargs)
    monkeypatch.setattr(cli,"GeminiEmbeddingProvider",FakeGemini)
    monkeypatch.setattr(cli,"load_public_corpus",lambda:(document(),document(chunk_id="d2")))
    key=tmp_path/"private.env";key.write_text("GEMINI_API_KEY=unit-secret",encoding="utf8")
    output=tmp_path/"run"
    monkeypatch.setattr(sys,"argv",["build","--provider","gemini","--key-file",str(key),"--output",str(output)])
    with pytest.raises(KeyboardInterrupt):cli.main()
    checkpoint=json.loads((output/"checkpoint.json").read_text(encoding="utf8"))
    assert checkpoint["stats"]["api_calls"]==3
    assert checkpoint["stats"]["input_bytes"]>0
    assert len(checkpoint["vectors"])==2
    assert "unit-secret" not in (output/"checkpoint.json").read_text(encoding="utf8")
