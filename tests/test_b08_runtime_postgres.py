import os
from hashlib import sha256
import pytest
from eng01.application import b06_service,CoreConflict,CoreMissing
from eng01.contracts import CoreEvaluate
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from eng01.infrastructure.runtime_binding import ReleaseBoundCoreStore
from tests.test_b08_capabilities import manifest
from tests.test_core_021_postgres import db,owner_case
from tests.test_core_020_b2_b3 import _c01_case
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B08 DB')]
def bound(runtime,release=None):return b06_service(ReleaseBoundCoreStore(PostgresCoreSessionStore(runtime),release or manifest()))
def test_release_binding_survives_restart_and_rejects_changed_profile(db):
    row,token,_=owner_case(db[0]);body=CoreEvaluate(expected_version=0,case_input=_c01_case())
    first=bound(db[1]).execute('EVALUATE',row['request_id'],token,'first',body)
    assert bound(db[1]).execute('READ',row['request_id'],token)==first
    assert bound(db[1]).execute('EVALUATE',row['request_id'],token,'first',body)==first
    changed=bound(db[1],manifest().model_copy(update={'policy_version':'other'}))
    assert changed.execute('READ',row['request_id'],token)==first
    with pytest.raises(CoreConflict):changed.execute('EVALUATE',row['request_id'],token,'different-release',body)
    with pytest.raises(CoreMissing):bound(db[1]).execute('READ',row['request_id'],'wrong')
def test_binding_cannot_bypass_expiry_or_stale_revision(db):
    from sqlalchemy import text
    row,token,_=owner_case(db[0]);svc=bound(db[1]);body=CoreEvaluate(expected_version=0,case_input=_c01_case())
    svc.execute('EVALUATE',row['request_id'],token,'first',body)
    with pytest.raises(CoreConflict):svc.execute('EVALUATE',row['request_id'],token,'new',body)
    with db[0].begin() as c:c.execute(text("UPDATE case_principals SET expires_at=clock_timestamp()-interval '1 second' WHERE credential_sha256=:h"),{'h':sha256(token.encode()).hexdigest()})
    with pytest.raises(CoreMissing):svc.execute('READ',row['request_id'],token)

def test_published_b02_profile_composes_real_scenario_factory_over_http(db,monkeypatch):
    from uuid import uuid4
    from eng01 import bootstrap
    from eng01.infrastructure.config import Settings
    from eng01.infrastructure.release_admin_store import PostgresReleaseAdminStore
    from eng01.application import ReleaseAdminService
    from tests.test_delivery_b02 import release
    from tests.test_b08_release_admin_postgres import operator
    from fastapi.testclient import TestClient
    subject='scenario-'+uuid4().hex;document=release(release_id=subject).model_dump(mode='json')
    service=ReleaseAdminService(PostgresReleaseAdminStore(db[1]));a,_=operator(db);b,_=operator(db)
    state=service.execute('CREATE',a,'PRODUCT',subject,{'expected_revision':0,'reason_code':'TEST','document':document})
    for action,who in [('SUBMIT',a),('APPROVE',b),('PUBLISH',b)]:state=service.execute(action,who,'PRODUCT',subject,{'expected_revision':state['revision'],'expected_digest':state['digest'],'reason_code':'TEST'})
    u=db[1].url;cfg=Settings(_env_file=None,db_host=u.host,db_port=u.port,db_name=u.database,db_user=u.username,db_password=u.password,
        core_sessions=True,agent_knowledge_preview=False,runtime_release_id=subject,runtime_release_digest=state['digest'])
    monkeypatch.setattr(bootstrap,'Settings',lambda:cfg)
    row,token,_=owner_case(db[0]);path=f"/internal/v1/core/cases/{row['request_id']}/session";headers={'Authorization':'Bearer '+token,'Idempotency-Key':'start'}
    app=bootstrap.create_application();client=TestClient(app)
    result=client.post(path,headers=headers,json=CoreEvaluate(expected_version=0,case_input=_c01_case()).model_dump(mode='json'))
    assert result.status_code==200,result.text
    assert result.json()['result']['targets'][0]['risk_level']=='HIGH'
    assert TestClient(bootstrap.create_application()).get(path,headers=headers).json()==result.json()
    assert client.get('/api/v1/scam/health').json()['llm_enabled'] is False
