import pytest
from fastapi.testclient import TestClient
from hashlib import sha256
from eng01.contracts import ProductReleaseManifest,ComponentPin
from eng01.application.capabilities import ComponentRuntime,CapabilityService
from eng01.application.runtime_registry import RuntimeRegistry

H=sha256(b'installed').hexdigest()
def manifest(**kw):
    return ProductReleaseManifest(release_id='test',scope='SOFTWARE_INTERNAL',code_commit='a'*40,
        policy_version='test',components=(ComponentPin(name='lexical',version='v1',profile='internal',sha256=H),),**kw)
def registry(*,enabled=True,adapter=True,digest=H,experimental=False,approved=True):
    r=RuntimeRegistry();r.register(manifest(),{'lexical':ComponentRuntime(enabled,object() if adapter else None,digest,experimental)},approved=approved)
    return r
@pytest.mark.parametrize('kw,state',[(dict(enabled=False),'OFF'),(dict(adapter=False),'UNAVAILABLE'),(dict(experimental=True),'EXPERIMENT_ONLY'),({},'READY'),(dict(digest='b'*64),'UNAVAILABLE')])
def test_capability_observes_actual_binding(kw,state):
    assert CapabilityService(registry(**kw)).get_capabilities(manifest())[0].state==state
def test_registry_rejects_missing_approval_unknown_and_digest_change():
    for r,m in [(registry(approved=False),manifest()),(registry(),manifest().model_copy(update={'policy_version':'changed'}))]:
        with pytest.raises(ValueError):r.resolve('SOFTWARE_INTERNAL',m.release_id,m.review_digest())
    with pytest.raises(ValueError):registry().resolve('PRODUCTION','test')
def test_registry_no_duplicate_or_mutable_inputs():
    r=registry()
    with pytest.raises(ValueError):r.register(manifest(),{},approved=True)
    assert r.resolve('SOFTWARE_INTERNAL','test').release==manifest()
def test_bootstrap_exposes_safe_capabilities_without_enabling_components(monkeypatch):
    import eng01.bootstrap as b
    from eng01.infrastructure.config import Settings
    monkeypatch.setattr(b,'Settings',lambda:Settings(_env_file=None,agent_knowledge_preview=False))
    c=TestClient(b.create_application());response=c.get('/api/v1/scam/capabilities')
    assert response.status_code==200
    rows={r['name']:r for r in response.json()['capabilities']}
    for name in ('rule_detectors','classifier','dense','llm'):assert rows[name]['state']=='OFF'
