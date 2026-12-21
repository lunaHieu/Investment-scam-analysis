import os,secrets
from uuid import uuid4
from hashlib import sha256
import pytest
from sqlalchemy import text
from tests.test_core_021_postgres import db
from eng01.infrastructure.release_admin_store import PostgresReleaseAdminStore
from eng01.application import ReleaseAdminService
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B08 DB')]

def operator(db,scopes=('KN_PREPARE','KN_REVIEW','RELEASE_ADMIN','OPS_READ')):
    token=secrets.token_urlsafe(32);actor=str(uuid4())
    with db[0].begin() as c:
        c.execute(text("INSERT INTO case_principals VALUES(CAST(:id AS uuid),'OPS_ADMIN',:hash,clock_timestamp()+interval '1 hour',false)"),{'id':actor,'hash':sha256(token.encode()).hexdigest()})
        for scope in scopes:c.execute(text('INSERT INTO backend_actor_grants(principal_id,scope) VALUES(CAST(:id AS uuid),:s)'),{'id':actor,'s':scope})
    return token,actor
def test_admin_requires_live_grants_and_independent_review(db):
    raw=PostgresReleaseAdminStore(db[1]);store=ReleaseAdminService(raw);a,actor=operator(db);b,_=operator(db)
    subject='product-'+uuid4().hex
    from tests.test_b08_capabilities import manifest
    m=manifest().model_copy(update={'release_id':subject});payload={'document':m.model_dump(mode='json'),'expected_revision':0,'reason_code':'TEST'}
    created=store.execute('CREATE',a,'PRODUCT',subject,payload)
    assert created['state']=='DRAFT'
    cmd={'expected_revision':1,'expected_digest':created['digest'],'reason_code':'REVIEW'}
    pending=store.execute('SUBMIT',a,'PRODUCT',subject,cmd)
    cmd['expected_revision']=2
    with pytest.raises(Exception,match='FORBIDDEN'):store.execute('APPROVE',a,'PRODUCT',subject,cmd)
    assert store.execute('APPROVE',b,'PRODUCT',subject,cmd)['state']=='APPROVED'
    assert raw.execute('READ','bad','PRODUCT',subject,{})['error']=='UNAUTHENTICATED'

def knowledge_document():
    from datetime import datetime,timedelta,timezone
    return {'rights_until':(datetime.now(timezone.utc)+timedelta(days=1)).isoformat(),'documents':[{'source_id':'licensed-source','title':'Policy','text':'A public reference document.',
        'source_url':'https://example.invalid/policy','source_locator':'article1','rights_record':'SYNTHETIC_TEST_ONLY'}]}
def test_kn_lifecycle_revoke_and_rollback_never_restore_revoked_source(db):
    from eng01.application import BackendError
    store=ReleaseAdminService(PostgresReleaseAdminStore(db[1]));a,_=operator(db);b,_=operator(db);subject='kn-'+uuid4().hex
    row=store.execute('CREATE',a,'KN',subject,{'expected_revision':0,'reason_code':'TEST','document':knowledge_document()})
    for action,credential in [('SUBMIT',a),('APPROVE',b),('PUBLISH',b)]:
        row=store.execute(action,credential,'KN',subject,{'expected_revision':row['revision'],'expected_digest':row['digest'],'reason_code':'TEST'})
    with db[0].connect() as c:assert c.execute(text('SELECT count(*) FROM knowledge_base WHERE kb_version=:v AND is_active'),{'v':subject}).scalar_one()==1
    row=store.execute('REVOKE',b,'KN',subject,{'expected_revision':row['revision'],'expected_digest':row['digest'],'reason_code':'TEST'})
    assert row['state']=='REVOKED'
    with pytest.raises(BackendError):store.execute('ROLLBACK',b,'KN',subject,{'expected_revision':row['revision'],'expected_digest':row['digest'],'reason_code':'TEST'})
    with db[0].connect() as c:assert c.execute(text('SELECT count(*) FROM knowledge_base WHERE kb_version=:v AND is_active'),{'v':subject}).scalar_one()==0

def test_revoke_after_retrieval_prevents_core_publish_and_history_is_labelled(db):
    from eng01.application import AgentKnowledgeService,reference_service,CoreConflict
    from eng01.contracts import CoreEvaluate
    from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
    from eng01.infrastructure.runtime_binding import ReleaseBoundCoreStore
    from eng01.infrastructure.operation_store import PostgresOperationStore
    from tests.test_b08_capabilities import manifest
    from tests.test_core_021_postgres import owner_case
    from tests.test_core_024_reference import Retriever,reported
    service=ReleaseAdminService(PostgresReleaseAdminStore(db[1]));a,_=operator(db);b,_=operator(db);subject='kn-uts-vlc-v1'
    doc=knowledge_document();doc['documents'][0]['source_id']='consumer-37';doc['documents'][0]['text']='<img src=x> Thông tin chi phí trong giao dịch từ xa.'
    row=service.execute('CREATE',a,'KN',subject,{'expected_revision':0,'reason_code':'TEST','document':doc})
    for action,who in [('SUBMIT',a),('APPROVE',b),('PUBLISH',b)]:row=service.execute(action,who,'KN',subject,{'expected_revision':row['revision'],'expected_digest':row['digest'],'reason_code':'TEST'})
    first,token,_=owner_case(db[0]);knowledge=AgentKnowledgeService(Retriever())
    bound=ReleaseBoundCoreStore(PostgresCoreSessionStore(db[1]),manifest(),managed_knowledge=True)
    positive=reference_service(bound,knowledge).execute('EVALUATE',first['request_id'],token,'positive',CoreEvaluate(expected_version=0,case_input=reported()))
    assert positive.result.targets[0].reference_context.status=='FOUND'
    class RevokeBeforeCommit(ReleaseBoundCoreStore):
        def commit(self,*args):
            service.execute('REVOKE',b,'KN',subject,{'expected_revision':row['revision'],'expected_digest':row['digest'],'reason_code':'TEST'})
            return super().commit(*args)
    second,token2,_=owner_case(db[0]);bound2=RevokeBeforeCommit(PostgresCoreSessionStore(db[1]),manifest(),managed_knowledge=True)
    with pytest.raises(CoreConflict):reference_service(bound2,knowledge).execute('EVALUATE',second['request_id'],token2,'revoked',CoreEvaluate(expected_version=0,case_input=reported()))
    status=PostgresOperationStore(db[1]).reference_status(token,first['request_id'])
    assert status['references'][0]['historical_status']=='FOUND' and status['references'][0]['current_source_status']=='REVOKED'
