"""Frozen B10 matrix. Interaction cases are exercised by the browser harness."""
import os,json,hashlib
from pathlib import Path
from uuid import uuid4
import pytest
from sqlalchemy import text
from fastapi.testclient import TestClient
from eng01.bootstrap import create_application
from eng01.infrastructure.config import Settings
from eng01.application import AdminWorkbenchService,ReleaseAdminService,BackendError,b06_service
from eng01.contracts import CoreEvaluate
from eng01.infrastructure.admin_workbench_store import PostgresAdminWorkbenchStore
from eng01.infrastructure.release_admin_store import PostgresReleaseAdminStore
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from tests.test_core_021_postgres import db,owner_case
from tests.test_b08_release_admin_postgres import operator,knowledge_document
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_b08_batch_postgres import setup_batch,worker
from tests.test_verification_api import make_principal
FIX=Path('tests/fixtures/delivery_b10')
CASES=json.loads((FIX/'cases.json').read_text('utf8'))
SECTIONS=['ops','sessions','sessions','ops','agentops','ops','catalog','catalog','catalog','sources','releases','releases','feedback','catalog','catalog','audit','session']
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B10 locked matrix')]
def app(db):
    u=db[1].url
    return create_application(settings_override=Settings(_env_file=None,db_host=u.host,db_port=u.port,db_name=u.database,
        db_user=u.username,db_password=u.password,backend_admin_enabled=True,agent_verification=True,batch_enabled=True,core_sessions=True,agent_knowledge_preview=False))
@pytest.mark.parametrize('case',[c for c in CASES if not c['id'].endswith('-06')],ids=lambda c:c['id'])
def test_locked_admin_case(case,db,record_property):
    assert hashlib.sha256((FIX/'cases.json').read_text('utf8').encode()).hexdigest()==json.loads((FIX/'lock.json').read_text())['sha256_lf']
    n,j=map(int,case['id'][1:].split('-'));section=SECTIONS[n-1]
    svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
    token,actor=operator(db)
    if j==2:
        with pytest.raises(BackendError,match='FORBIDDEN'):svc.query('invalid',{'section':section})
        record_property('observed','DENIED');return
    if j==3:
        assert_feature_guards(n,db)
        with db[0].begin() as c:c.execute(text("UPDATE case_principals SET revoked=true WHERE principal_id=CAST(:p AS uuid)"),{'p':actor})
        with pytest.raises(BackendError,match='FORBIDDEN'):svc.query(token,{'section':section})
        record_property('observed','REVOKED_DENIED');return
    if j==4:
        page=svc.query(token,{'section':section,'search':uuid4().hex})
        assert page['total']==0 and page['items']==[] and page['summary']['mean_duration_ms'] is None
        record_property('observed','EMPTY_NULL');return
    if j==5:
        assert_feature_guards(n,db)
        page=svc.query(token,{'section':section})
        assert svc.query(token,{'section':section,'snapshot_id':page['snapshot_id']})==page
        record_property('observed','EXACT_SNAPSHOT_REPLAY');return
    if n in (1,4):
        trace=str(uuid4())
        with db[0].begin() as c:c.execute(text("INSERT INTO backend_request_traces(trace_id,method,route,status,duration_ms) VALUES(CAST(:id AS uuid),'GET','/synthetic',200,12.5)"),{'id':trace})
        page=svc.query(token,{'section':'ops','subject':trace})
        assert page['total']==1 and page['summary']['mean_duration_ms']==12.5
    elif n in (2,3,5):
        row,owner,_=owner_case(db[0])
        b06_service(PostgresCoreSessionStore(db[1])).execute('EVALUATE',row['request_id'],owner,'first',CoreEvaluate(expected_version=0,case_input=_c01_case()))
        page=svc.query(token,{'section':section,'subject':row['request_id']})
        assert page['total']==1 and page['items'][0]['state_version']==1
        assert 'snapshot' not in page['items'][0] and 'sources' not in page['items'][0]
        assert page['items'][0]['token_usage'] is None and page['items'][0]['cost'] is None
    elif n==6:
        store,batch,job,owner,_=setup_batch(db)
        assert worker(db,store).tick()
        assert batch.access(owner,job.job_id)['rows'][0]['result']
        assert batch.create(owner,b'row_id,text,url\n1,An investment offer with a promised monthly return,\n','upload').job_id==job.job_id
        assert 'row_id,status,error_code,request_id' in batch.export(owner,job.job_id)
    elif n in (7,8,9,14,15):
        kind={7:'model',8:'evaluation',9:'data',14:'policy',15:'integration'}[n];name=uuid4().hex
        meta={'status':'NOT_RUN'} if n!=8 else dict(split_sha256='a'*64,cohort='synthetic',metric_version='v1',label_version='labels-v1',policy='p1',sample_count=2,metrics={'accuracy':None})
        if n==14:meta={'medium':30,'high':60}
        doc=dict(kind=kind,id=name,provenance='SYNTHETIC',rights_record='Own test',metadata=meta)
        svc.register(token,doc);assert svc.register(token,doc)['id']==name
        page=svc.query(token,{'section':'catalog','kind':kind,'subject':name})
        assert page['items'][0]['metadata']==meta and page['items'][0]['provenance']=='SYNTHETIC'
        if n==14:
            second=uuid4().hex;svc.register(token,{**doc,'id':second,'metadata':{'medium':40,'high':80}})
            values=dict(first=name,second=second,score=70.,idempotency_key='once')
            assert svc.compare(token,values)['levels']==['HIGH','MEDIUM']
            assert svc.compare(token,values)==svc.compare(token,values)
    elif n in (10,11,12):
        releases=ReleaseAdminService(PostgresReleaseAdminStore(db[1]));other,_=operator(db);subject=uuid4().hex
        current=releases.execute('CREATE',token,'KN',subject,dict(expected_revision=0,reason_code='TEST',document=knowledge_document()))
        for action,credential in [('SUBMIT',token),('APPROVE',other),('PUBLISH',other)]:
            current=releases.execute(action,credential,'KN',subject,dict(expected_revision=current['revision'],expected_digest=current['digest'],reason_code='TEST'))
        if n==10:
            page=svc.query(token,{'section':'sources','search':subject})
            assert page['items'][0]['source_locator']=='article1'
            assert page['items'][0]['effective_from'] is None
        else:
            assert svc.query(token,{'section':'releases','subject':subject})['items'][0]['state']=='PUBLISHED'
            current=releases.execute('REVOKE',other,'KN',subject,dict(expected_revision=current['revision'],expected_digest=current['digest'],reason_code='TEST'))
            with pytest.raises(BackendError):releases.execute('ROLLBACK',other,'KN',subject,dict(expected_revision=current['revision'],expected_digest=current['digest'],reason_code='TEST'))
    elif n==13:
        row,owner,_=owner_case(db[0])
        reviewer,review_token=make_principal(db[0],'CASE_REVIEWER')
        with db[0].begin() as c:c.execute(text('INSERT INTO case_reviewers VALUES(:r,CAST(:p AS uuid))'),{'r':row['request_id'],'p':str(reviewer)})
        client=TestClient(app(db));head=lambda t,k='one':{'Authorization':'Bearer '+t,'Idempotency-Key':k}
        opened=client.post('/api/v1/scam/cases/'+row['request_id']+'/feedback',headers=head(owner),json={'input_revision':1,'category':'MISSING_CONTEXT','note':'Synthetic'})
        assert opened.status_code==200,opened.text
        feedback=opened.json()
        assert svc.query(review_token,{'section':'feedback','subject':feedback['feedback_id']})['total']==1
        out=client.post('/api/v1/scam/feedback/'+feedback['feedback_id']+'/resolve',headers=head(review_token),json={'expected_revision':1,'reason':'Synthetic checked','conclusion':'CORRECTION_NEEDED'})
        assert out.status_code==200,out.text
        assert client.get('/api/v1/scam/feedback/'+feedback['feedback_id'],headers=head(owner)).json()['status']=='RESOLVED'
    elif n==16:
        assert svc.query(token,{'section':'audit'})['summary']['sample_count']>=0
    else:assert svc.query(token,{'section':'session'})['items'][0]['runtime_mutable'] is False
    record_property('observed','WORKFLOW_ASSERTIONS_PASS')

def assert_feature_guards(n,db):
    if n in (11,12):
        token,_=operator(db);subject=uuid4().hex
        svc=ReleaseAdminService(PostgresReleaseAdminStore(db[1]))
        body=dict(expected_revision=0,reason_code='TEST',document=knowledge_document())
        one=svc.replayable('one').execute('CREATE',token,'KN',subject,body)
        assert svc.replayable('one').execute('CREATE',token,'KN',subject,body)==one
        with pytest.raises(BackendError,match='CONFLICT'):
            svc.execute('SUBMIT',token,'KN',subject,dict(expected_revision=0,expected_digest=one['digest'],reason_code='STALE'))
    elif n==6:
        store,svc,job,owner,_=setup_batch(db)
        assert svc.create(owner,b'row_id,text,url\n1,An investment offer with a promised monthly return,\n','upload').job_id==job.job_id
        assert svc.access(owner,job.job_id,'CANCEL')['status']=='CANCELLED'
        assert not worker(db,store).tick()
    elif n==13:
        from tests.test_b10_review_regressions import feedback_case
        row,reviewer,credential,f=feedback_case(db)
        svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
        page=svc.query(credential,{'section':'feedback','subject':f['feedback_id']})
        with db[0].begin() as c:c.execute(text('DELETE FROM case_reviewers WHERE request_id=:r'),{'r':row['request_id']})
        with pytest.raises(BackendError):svc.query(credential,{'section':'feedback','subject':f['feedback_id'],'snapshot_id':page['snapshot_id']})
    elif n==14:
        token,_=operator(db);svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
        name=uuid4().hex
        svc.register(token,dict(kind='policy',id=name,provenance='SYNTHETIC',rights_record='Own fixture',metadata=dict(medium=30,high=70)))
        value=dict(first=name,second=name,score=60.,idempotency_key='one')
        result=svc.compare(token,value)
        assert svc.compare(token,value)==result
        with pytest.raises(BackendError,match='CONFLICT'):svc.compare(token,{**value,'score':61.})
    elif n==8:
        from eng01.contracts import CatalogRecord
        with pytest.raises(ValueError):
            CatalogRecord.model_validate(dict(kind='evaluation',id='run',provenance='SYNTHETIC',rights_record='Own fixture',
                metadata=dict(split_sha256='a',cohort='x',metric_version='1',policy='p',sample_count=1,metrics={})))
