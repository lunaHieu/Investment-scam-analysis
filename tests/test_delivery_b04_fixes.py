"""Fresh Q1-Q3 counterexamples; no provider/network in fault tests."""
import json,os,queue,subprocess,sys,threading
from pathlib import Path
from datetime import date
import pytest
import eng01.contracts as contracts
from tests.test_delivery_b04 import profile,document,Encoder

def test_cache_rejects_second_snapshot_and_keeps_cumulative_budget(tmp_path):
    from eng01.infrastructure.knowledge_embeddings import EmbeddingRunCache
    path=tmp_path/"run"/"checkpoint.json"
    a=EmbeddingRunCache(path,profile(),"a"*64)
    try:
        a.stats={"api_calls":1,"input_bytes":100};a.save()
        with pytest.raises(ValueError):EmbeddingRunCache(path,profile(),"a"*64,resume=True)
    finally:
        if hasattr(a,"close"):a.close()
    with EmbeddingRunCache(path,profile(),"a"*64,resume=True) as b:
        assert b.stats=={"api_calls":1,"input_bytes":100}
        b.stats={"api_calls":2,"input_bytes":200};b.save()
    with EmbeddingRunCache(path,profile(),"a"*64,resume=True) as c:
        assert c.stats=={"api_calls":2,"input_bytes":200}

def test_lease_is_exclusive_across_processes_and_released_on_crash(tmp_path):
    import time
    import eng01.infrastructure.knowledge_embeddings as m
    assert hasattr(m,"EmbeddingRunLease")
    run=tmp_path/"job"
    code="""import sys
from eng01.infrastructure.knowledge_embeddings import EmbeddingRunLease
with EmbeddingRunLease(sys.argv[1]):
    print('HELD',flush=True)
    sys.stdin.readline()
"""
    env={**os.environ,"PYTHONPATH":str(Path(__file__).resolve().parents[1]/"src")}
    child=subprocess.Popen([sys.executable,"-B","-u","-c",code,str(run)],stdin=subprocess.PIPE,
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
    try:
        assert child.stdout.readline().strip()=="HELD"
        with pytest.raises(ValueError):
            with m.EmbeddingRunLease(run):pytest.fail("Second process admitted")
        child.terminate();child.wait(timeout=10)
        # Windows process wait can complete just before its file locks are reaped.
        # Keep live-owner exclusion above strict; bound eventual crash cleanup here.
        deadline=time.monotonic()+2
        while True:
            try:
                with m.EmbeddingRunLease(run):pass
            except ValueError:
                if time.monotonic()>=deadline:raise
                time.sleep(.01)
            else:break
    finally:
        if child.poll() is None:child.kill();child.wait()
        for p in (child.stdin,child.stdout,child.stderr):p.close()

def test_failed_cache_restore_releases_run_ownership(tmp_path):
    from eng01.infrastructure.knowledge_embeddings import EmbeddingRunCache
    path=tmp_path/"run"/"checkpoint.json"
    c=EmbeddingRunCache(path,profile(),"a"*64)
    assert hasattr(c,"close")
    c.save();c.close()
    with pytest.raises(ValueError):EmbeddingRunCache(path,profile(),"b"*64,resume=True)
    with EmbeddingRunCache(path,profile(),"a"*64,resume=True):pass

class Pipe:
    def __init__(self,error=None):self.error=error;self.closed=False;self.sent=0
    def write(self,line):
        self.sent+=1
        if self.error:raise self.error()
    def flush(self):pass
    def close(self):self.closed=True
class Process:
    def __init__(self,error=None):self.stdin=Pipe(error);self.stdout=Pipe();self.terminated=False
    def poll(self):return 0
class Late:
    def __init__(self,error):self.error=error;self.calls=0
    def get(self,timeout):
        self.calls+=1
        if self.calls==1:raise self.error()
        return json.dumps({"vectors":[[1.,0.]],"peak_rss":1})

@pytest.mark.parametrize("error",[KeyboardInterrupt,SystemExit])
@pytest.mark.parametrize("stage",["write","receive"])
def test_every_interruption_permanently_invalidates_local_provider(error,stage):
    from eng01.infrastructure.knowledge_embeddings import LocalBgeProvider
    p=LocalBgeProvider.__new__(LocalBgeProvider)
    p._profile=profile();p._broken=False;p._lock=threading.Lock()
    p.process=Process(error if stage=="write" else None);p._queue=Late(error)
    p.metadata={"peak_rss":0}
    with pytest.raises(error):p.encode_query("A")
    assert p._broken and p.process.stdin.closed and p.process.stdout.closed
    sent=p.process.stdin.sent;received=p._queue.calls
    with pytest.raises(ValueError):p.encode_query("B")
    assert (sent,received)==(p.process.stdin.sent,p._queue.calls)

def test_query_lineage_is_bound_by_encoder_and_rejected_before_db():
    from eng01.infrastructure.knowledge_embeddings import GeminiEmbeddingProvider
    from eng01.infrastructure.knowledge_index import PostgresVectorIndex
    from eng01.application import build_vector_index
    assert hasattr(contracts,"EmbeddingQuery")
    p=profile();b=build_vector_index("typed",p,(document(),),Encoder(p))
    class NoDb:
        def begin(self):pytest.fail("Foreign query reached DB")
    index=PostgresVectorIndex(NoDb())
    foreign=contracts.EmbeddingQuery.from_vector(p.model_copy(update={"revision":"other"}),(1.,0.))
    args=dict(as_of=date(2026,12,15),allowed_sources=frozenset({"s1"}))
    with pytest.raises(ValueError):index.search(b,foreign,**args)
    with pytest.raises(ValueError):index.search(b,(1.,0.),**args)
    e=GeminiEmbeddingProvider("unit-secret",send=lambda *a:{"embedding":{"values":[1.]+[0.]*767}})
    q=e.encode_query("public")
    assert isinstance(q,contracts.EmbeddingQuery) and q.profile_sha256==e.profile.digest()
    assert len(q.values)==768

def test_ranking_also_rejects_foreign_query():
    from scripts.build_kn_index import score
    from eng01.application import build_vector_index
    assert hasattr(contracts,"EmbeddingQuery")
    p=profile();b=build_vector_index("typed",p,(document(),),Encoder(p))
    q=contracts.EmbeddingQuery.from_vector(p.model_copy(update={"query_prefix":"other"}),(1.,0.))
    with pytest.raises(ValueError):score(b,[q],[{"id":"test","query":"q","as_of":"2026-12-15","required":["d1"]}])


def test_cli_second_run_fails_before_corpus_or_provider(tmp_path,monkeypatch):
    from eng01.infrastructure.knowledge_embeddings import EmbeddingRunLease
    from scripts import build_kn_index as cli
    run=tmp_path/"job"
    monkeypatch.setattr(cli,"load_public_corpus",lambda:pytest.fail("Loser read corpus"))
    monkeypatch.setattr(cli,"GeminiEmbeddingProvider",lambda *a,**k:pytest.fail("Loser opened provider"))
    monkeypatch.setattr(sys,"argv",["build","--provider","gemini","--output",str(run),"--resume"])
    with EmbeddingRunLease(run):
        with pytest.raises(ValueError):cli.main()

def test_borrowed_lease_never_transfers_between_live_caches(tmp_path):
    from eng01.infrastructure.knowledge_embeddings import EmbeddingRunLease,EmbeddingRunCache
    path=tmp_path/"job"/"checkpoint.json"
    with EmbeddingRunLease(path.parent) as lease:
        a=EmbeddingRunCache(path,profile(),"a"*64,lease=lease)
        with pytest.raises(ValueError):EmbeddingRunCache(path,profile(),"a"*64,lease=lease)
        a.save();a.close()
        with EmbeddingRunCache(path,profile(),"a"*64,resume=True,lease=lease):pass

@pytest.mark.parametrize("values",[(1.,),(2.,0.),(float("nan"),0.),(True,0.)])
def test_query_invalid_values_cannot_reach_db(values):
    from eng01.application import build_vector_index
    from eng01.infrastructure.knowledge_index import PostgresVectorIndex
    p=profile();b=build_vector_index("typed",p,(document(),),Encoder(p))
    good=contracts.EmbeddingQuery.from_vector(p,(1.,0.))
    forged=good.model_copy(update={"values":values})
    class NoDb:
        def begin(self):pytest.fail("Invalid query reached DB")
    with pytest.raises(ValueError):PostgresVectorIndex(NoDb()).search(
        b,forged,as_of=date(2026,12,15),allowed_sources=frozenset({"s1"}))
