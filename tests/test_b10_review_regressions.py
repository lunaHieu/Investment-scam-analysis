"""Counterexamples from the single independent B10 review."""
import os
from uuid import uuid4
import pytest
from sqlalchemy import text
from fastapi.testclient import TestClient
from tests.test_core_021_postgres import db,owner_case
from tests.test_b08_release_admin_postgres import operator,knowledge_document
from tests.test_verification_api import make_principal
from tests.test_delivery_b10 import app
from eng01.application import AdminWorkbenchService,BackendError
from eng01.infrastructure.admin_workbench_store import PostgresAdminWorkbenchStore
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='B10 isolated review regressions')]
def feedback_case(db,ttl=590):
    row,owner,_=owner_case(db[0],ttl=ttl);reviewer,token=make_principal(db[0],'CASE_REVIEWER')
    with db[0].begin() as c:c.execute(text('INSERT INTO case_reviewers VALUES(:r,CAST(:p AS uuid))'),{'r':row['request_id'],'p':str(reviewer)})
    client=TestClient(app(db))
    r=client.post('/api/v1/scam/cases/'+row['request_id']+'/feedback',headers={'Authorization':'Bearer '+owner,'Idempotency-Key':'test'},json={'input_revision':1,'category':'OTHER','note':'Private synthetic note'})
    assert r.status_code==200,r.text
    return row,reviewer,token,r.json()
@pytest.mark.parametrize('invalidate',['assignment','expiry'])
def test_feedback_current_authority_guards_snapshot_and_quarantine(db,invalidate):
    row,reviewer,token,f=feedback_case(db,ttl=4 if invalidate=='expiry' else 590);svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
    q={'section':'feedback','subject':f['feedback_id']};page=svc.query(token,q)
    assert page['total']==1
    if invalidate=='assignment':
        with db[0].begin() as c:c.execute(text('DELETE FROM case_reviewers WHERE request_id=:r'),{'r':row['request_id']})
    else:
        from time import sleep
        sleep(4.05)
    assert svc.query(token,q)['total']==0
    with pytest.raises(BackendError):svc.query(token,{**q,'snapshot_id':page['snapshot_id']})
    with pytest.raises(BackendError):svc.quarantine(token,f['feedback_id'],1)
def test_feedback_detail_contains_authorized_p1_and_input_revision(db):
    row,reviewer,token,f=feedback_case(db)
    page=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1])).query(token,{'section':'feedback-detail','subject':f['feedback_id']})
    assert page['items'][0]['p1']['p1_id']==f['p1_id']
    assert page['items'][0]['input_revision']==1
def test_release_detail_has_documents_history_and_current_revision(db):
    from eng01.application import ReleaseAdminService
    from eng01.infrastructure.release_admin_store import PostgresReleaseAdminStore
    token,_=operator(db);name=uuid4().hex
    row=ReleaseAdminService(PostgresReleaseAdminStore(db[1])).execute('CREATE',token,'KN',name,dict(expected_revision=0,reason_code='REVIEW',document=knowledge_document()))
    item=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1])).query(token,{'section':'release-detail','kind':'KN','subject':name})['items'][0]
    assert item['revision']==row['revision'] and item['document']['documents'][0]['text']
    assert item['history'][0]['action']=='CREATE'

def test_feedback_inbox_rejects_other_caller_mode(db):
    from tests.db_support import request_fixture
    owner,_=make_principal(db[0]);reviewer,token=make_principal(db[0],'CASE_REVIEWER')
    with db[0].begin() as c:
        row=request_fixture(c,make_session=False,caller_mode='mfi01_orc01')
        c.execute(text('INSERT INTO case_owners VALUES(:r,CAST(:o AS uuid))'),{'r':row['request_id'],'o':str(owner)})
        c.execute(text('INSERT INTO case_reviewers VALUES(:r,CAST(:p AS uuid))'),{'r':row['request_id'],'p':str(reviewer)})
        fid=str(uuid4())
        c.execute(text("INSERT INTO case_feedback(feedback_id,request_id,owner_id,p1_id,input_revision,category,note,create_key,create_payload,create_receipt) VALUES(CAST(:f AS uuid),:r,CAST(:o AS uuid),CAST(:p AS uuid),1,'OTHER','Mode fixture',:k,'{}','{}')"),
            {'f':fid,'r':row['request_id'],'o':str(owner),'p':row['p1_id'],'k':'a'*64})
    svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
    assert svc.query(token,{'section':'feedback','subject':fid})['total']==0
    with pytest.raises(BackendError):svc.quarantine(token,fid,1)

def test_lost_release_response_replays_with_same_key_without_second_transition(db):
    from eng01.application import ReleaseAdminService
    from eng01.infrastructure.release_admin_store import PostgresReleaseAdminStore
    token,actor=operator(db);name=uuid4().hex
    svc=ReleaseAdminService(PostgresReleaseAdminStore(db[1]))
    body=dict(expected_revision=0,reason_code='REVIEW',document=knowledge_document())
    first=svc.replayable('create').execute('CREATE',token,'KN',name,body)
    assert svc.replayable('create').execute('CREATE',token,'KN',name,body)==first
    with pytest.raises(BackendError,match='CONFLICT'):svc.replayable('create').execute('CREATE',token,'KN',name,{**body,'reason_code':'OTHER'})
    with db[0].connect() as c:
        assert c.execute(text("SELECT count(*) FROM backend_release_audit WHERE subject_id=:s AND action='CREATE'"),{'s':name}).scalar_one()==1
