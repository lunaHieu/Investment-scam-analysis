import os
from hashlib import sha256
import pytest
from sqlalchemy import text,create_engine
from eng01.application import BatchService,BatchWorker,CaseAssessmentService,AnalysisService,BackendError,b06_service
from eng01.infrastructure.batch_store import PostgresBatchStore
from eng01.infrastructure.verification_pilot import PilotVerificationStore
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from tests.test_core_021_postgres import db,owner_case
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B08 DB')]
BINDING={'release_id':'offline-test','release_sha256':'a'*64,'profile':'SOFTWARE_INTERNAL'}
CSV=b'row_id,text,url\n1,An investment offer with a promised monthly return,\n'
def setup_batch(db,body=CSV):
    row,token,owner=owner_case(db[0]);store=PostgresBatchStore(db[1],db[0]);service=BatchService(store,BINDING)
    receipt=service.create(token,body,'upload');return store,service,receipt,token,owner
def worker(db,store,core=None):return BatchWorker(store,CaseAssessmentService(PilotVerificationStore(lambda:db[1]),AnalysisService()),binding=BINDING,core=core)
def test_worker_restarts_after_assessment_commit_without_duplicate_assessment(db):
    store,service,receipt,token,owner=setup_batch(db)
    claim=store.claim();assert claim['job_id']==receipt.job_id
    from eng01.contracts import AssessmentCreate
    key='batch-'+sha256((claim['job_id']+'\0'+claim['row_id']).encode()).hexdigest()
    payload=AssessmentCreate.model_validate(claim['payload'])
    first=CaseAssessmentService(PilotVerificationStore(lambda:db[1]),AnalysisService()).for_batch(claim).execute_hashed(claim['credential_hash'],payload,key)
    with db[0].begin() as c:c.execute(text("UPDATE batch_rows SET lease_until=clock_timestamp()-interval '1 second' WHERE job_id=CAST(:j AS uuid)"),{'j':receipt.job_id})
    assert worker(db,store).tick()
    result=service.access(token,receipt.job_id)
    assert result['status']=='PARTIAL' and result['rows'][0]['result']['request_id']==first['request_id']
    assert not worker(db,store).tick()
    with db[0].connect() as c:assert c.execute(text('SELECT count(*) FROM case_assessments a JOIN case_owners o USING(request_id) WHERE o.principal_id=CAST(:p AS uuid)'),{'p':owner}).scalar_one()==1
def test_batch_replay_conflict_foreign_and_cancel(db):
    store,service,receipt,token,_=setup_batch(db)
    assert service.create(token,CSV,'upload').job_id==receipt.job_id
    with pytest.raises(BackendError,match='CONFLICT'):service.create(token,CSV.replace(b'1,',b'2,'),'upload')
    _,other,_=owner_case(db[0])
    with pytest.raises(BackendError,match='NOT_FOUND'):service.access(other,receipt.job_id)
    assert service.access(token,receipt.job_id,'CANCEL')['status']=='CANCELLED'
    assert not worker(db,store).tick()
def test_worker_core_path_has_actual_receipt_without_explanation(db):
    store,service,receipt,token,_=setup_batch(db)
    assert worker(db,store,b06_service(PostgresCoreSessionStore(db[1]))).tick()
    data=service.access(token,receipt.job_id)
    assert data['rows'][0]['status']!='FAILED',data
    assert data['rows'][0]['result']['assessment_id']
def test_expired_batch_and_deleted_case_never_export_cached_result(db):
    store,service,receipt,token,_=setup_batch(db);worker(db,store).tick()
    from eng01.application import CaseAccessService
    data=service.access(token,receipt.job_id);request_id=data['rows'][0]['result']['request_id']
    CaseAccessService(PilotVerificationStore(lambda:db[1])).execute('DELETE',token,request_id)
    assert service.access(token,receipt.job_id)['rows'][0]['result'] is None
    with db[0].begin() as c:c.execute(text("UPDATE batch_jobs SET expires_at=clock_timestamp()-interval '1 second' WHERE job_id=CAST(:j AS uuid)"),{'j':receipt.job_id})
    with pytest.raises(BackendError,match='NOT_FOUND'):service.export(token,receipt.job_id)

def test_delayed_worker_inherits_original_raw_deadline_across_assessment_and_core(db):
    from time import sleep
    from eng01.application import CoreMissing,VerifyMissing
    store,service,receipt,token,_=setup_batch(db)
    with db[0].begin() as c:
        deadline=c.execute(text("UPDATE batch_jobs SET created_at=clock_timestamp()-interval '9 minutes',expires_at=clock_timestamp()+interval '2 seconds' WHERE job_id=CAST(:j AS uuid) RETURNING expires_at"),{'j':receipt.job_id}).scalar_one()
    core=b06_service(PostgresCoreSessionStore(db[1]))
    assert worker(db,store,core).tick()
    data=service.access(token,receipt.job_id)
    request_id=data['rows'][0]['result']['request_id']
    with db[0].connect() as c:
        assert c.execute(text('SELECT expires_at FROM analysis_requests WHERE request_id=:r'),{'r':request_id}).scalar_one()==deadline
        assert c.execute(text('SELECT bool_and(expires_at=:deadline) FROM analysis_sources WHERE request_id=:r'),{'r':request_id,'deadline':deadline}).scalar_one()
    sleep(2.05)
    with pytest.raises(VerifyMissing):CaseAssessmentService(PilotVerificationStore(lambda:db[1]),AnalysisService()).read(token,request_id)
    with pytest.raises(CoreMissing):core.execute('READ',request_id,token)

def test_expiry_between_claim_and_assessment_creation_cannot_copy_raw(db,monkeypatch):
    store,_,receipt,_,owner=setup_batch(db);claim=store.claim()
    with db[0].begin() as c:
        before=c.execute(text('SELECT count(*) FROM case_assessments WHERE principal_id=CAST(:p AS uuid)'),{'p':owner}).scalar_one()
        c.execute(text("UPDATE batch_jobs SET expires_at=clock_timestamp()-interval '1 second' WHERE job_id=CAST(:j AS uuid)"),{'j':receipt.job_id})
    monkeypatch.setattr(store,'claim',lambda:claim)
    assert worker(db,store).tick()
    with db[0].connect() as c:assert c.execute(text('SELECT count(*) FROM case_assessments WHERE principal_id=CAST(:p AS uuid)'),{'p':owner}).scalar_one()==before

def test_single_and_batch_have_same_semantic_digest_after_lease_recovery(db):
    import json
    from eng01.contracts import AssessmentCreate, CaseInput, CaseSource, CoreEvaluate, Source

    store, service, job, token, _ = setup_batch(db)
    core = b06_service(PostgresCoreSessionStore(db[1]))
    intake = CaseAssessmentService(PilotVerificationStore(lambda: db[1]), AnalysisService())
    message = 'An investment offer with a promised monthly return'
    one = intake.execute(token, AssessmentCreate(text=message, include_explanation=False), 'single-intake')
    source = CaseSource(source=Source(source_id='text', kind='TEXT', content=message),
                        provenance='USER_PROVIDED')
    case = CaseInput(case_id=one['request_id'], sources=(source,))
    direct = core.execute('EVALUATE', one['request_id'], token, 'single-core',
                          CoreEvaluate(expected_version=0, case_input=case)).result

    # Pause the first worker at its lease boundary. Let the replacement finish first.
    stale = store.claim()
    assert stale['job_id'] == job.job_id
    with db[0].begin() as connection:
        connection.execute(text("UPDATE batch_rows SET lease_until=clock_timestamp()-interval '1 second' "
                                "WHERE job_id=CAST(:job AS uuid)"), {'job': job.job_id})
    assert worker(db, store, core).tick()
    row = service.access(token, job.job_id)['rows'][0]
    store.finish(stale, 'FAILED', 'PROCESSING_UNAVAILABLE', None, None)
    assert service.access(token, job.job_id)['rows'][0] == row
    result = row['result']
    assert result['request_id'] != one['request_id']
    assert result['assessment_id'] == direct.assessment_id  # Scoped to the case, both at revision one.
    fields = {'target_id', 'risk_level', 'processing_status', 'risk_maturity'}
    expected = [target.model_dump(mode='json', include=fields) for target in direct.targets]
    assert expected

    def digest(state, targets):
        return sha256(json.dumps([state, targets], sort_keys=True).encode()).digest()

    assert digest(result['intake_state'], result['targets']) == digest(one['state'], expected)
