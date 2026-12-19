"""Fresh confirmation controls, locked before first execution; no external I/O."""
import json,threading
from pathlib import Path
import pytest
from tests.test_delivery_b04 import profile
from tests.test_delivery_b04_fixes import Process,Pipe
from eng01.contracts import EmbeddingQuery
from eng01.infrastructure.knowledge_embeddings import EmbeddingRunLease,EmbeddingRunCache,GeminiEmbeddingProvider,LocalBgeProvider

def test_fc01_independent_runs_are_not_globally_serialized(tmp_path):
    with EmbeddingRunLease(tmp_path/"a"):
        with EmbeddingRunLease(tmp_path/"b"):pass

def test_fc02_wrong_lease_cannot_release_owner(tmp_path):
    with EmbeddingRunLease(tmp_path/"a") as lease:
        with pytest.raises(ValueError):EmbeddingRunCache(tmp_path/"b"/"checkpoint.json",profile(),"a"*64,lease=lease)
        with EmbeddingRunCache(tmp_path/"a"/"checkpoint.json",profile(),"a"*64,lease=lease) as c:c.save()

def test_fc03_expired_lease_blocks_stale_cache(tmp_path):
    lease=EmbeddingRunLease(tmp_path/"a").__enter__()
    c=EmbeddingRunCache(tmp_path/"a"/"checkpoint.json",profile(),"a"*64,lease=lease)
    lease.close()
    try:
        with pytest.raises(ValueError):c.save()
        with EmbeddingRunCache(tmp_path/"a"/"checkpoint.json",profile(),"a"*64) as fresh:fresh.save()
    finally:c.close()

def test_fc04_reservation_disk_failure_prevents_dispatch(tmp_path,monkeypatch):
    sent=[]
    with EmbeddingRunCache(tmp_path/"a"/"checkpoint.json",profile(),"a"*64) as cache:
        def reserve(c,b):
            cache.stats={"api_calls":c,"input_bytes":b};cache.save()
        def disk_failure(*args):raise OSError("simulated disk full")
        monkeypatch.setattr(Path,"replace",disk_failure)
        p=GeminiEmbeddingProvider("unit-secret",reserve=reserve,send=lambda *a:sent.append(a))
        with pytest.raises(OSError):p.encode_query("public")
        assert sent==[] and p.calls==1

@pytest.mark.parametrize("error",[KeyboardInterrupt,SystemExit])
def test_fc05_fc06_startup_interruption_closes_worker(error,monkeypatch):
    import subprocess
    worker=Process()
    worker.stdout.readline=lambda *a:""
    monkeypatch.setattr(subprocess,"Popen",lambda *a,**k:worker)
    monkeypatch.setattr(LocalBgeProvider,"_receive",lambda *a:(_ for _ in ()).throw(error()))
    with pytest.raises(error):LocalBgeProvider("unit-python","unit-model")
    assert worker.stdin.closed and worker.stdout.closed

def test_fc07_query_roundtrip_keeps_full_profile_binding():
    p=profile(run_namespace="one")
    q=EmbeddingQuery.from_vector(p,(1.,0.))
    restored=EmbeddingQuery.model_validate_json(q.model_dump_json())
    assert restored.validated_values(p)==(1.,0.)
    with pytest.raises(ValueError):restored.validated_values(p.model_copy(update={"run_namespace":"two"}))

@pytest.mark.parametrize("error",[KeyboardInterrupt,SystemExit,RuntimeError])
def test_thread_start_failure_closes_spawned_worker(error,monkeypatch):
    import subprocess,threading
    worker=Process()
    monkeypatch.setattr(subprocess,"Popen",lambda *a,**k:worker)
    monkeypatch.setattr(threading.Thread,"start",lambda *a:(_ for _ in ()).throw(error()))
    with pytest.raises(error):LocalBgeProvider("unit-python","unit-model")
    assert worker.stdin.closed and worker.stdout.closed
