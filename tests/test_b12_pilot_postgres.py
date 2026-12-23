"""Real PostgreSQL control, stale results, authority and immutable history."""
import os
from uuid import uuid4
import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from tests.test_core_021_postgres import db,owner_case,service
from tests.test_b08_release_admin_postgres import operator
from tests.test_core_020_b2_b3 import _c01_case
from eng01.contracts import PilotControl,CoreEvaluate,PilotIncident
from eng01.application import PilotOperationsService,BackendError,CoreUnavailable
from eng01.infrastructure.pilot_operations_store import PostgresPilotOperationsStore
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B12 PostgreSQL')]

@pytest.fixture
def pilot(db):
    token,actor=operator(db)
    svc=PilotOperationsService(PostgresPilotOperationsStore(db[1]))
    with db[0].begin() as c:c.exec_driver_sql('DELETE FROM pilot_events; DELETE FROM pilot_state')
    yield svc,token,actor
    with db[0].begin() as c:c.exec_driver_sql('DELETE FROM pilot_events; DELETE FROM pilot_state')

def control(pilot,action,epoch,key=None,seconds=1800):
    svc,token,_=pilot
    return svc.control(token,key or uuid4().hex,PilotControl(action=action,expected_epoch=epoch,reason_code='TEST',lease_seconds=seconds))

def test_b12_default_pause_resume_two_connections(db,pilot):
    assert pilot[0].status(pilot[1])['state']=='PAUSED'
    r=control(pilot,'RESUME',0)
    other=PilotOperationsService(PostgresPilotOperationsStore(db[1]))
    assert other.status(pilot[1])['epoch']==r['epoch']==1
    assert control(pilot,'PAUSE',1)['state']=='PAUSED'

def test_b12_pause_wins_against_late_commit(db,pilot):
    row,token,_=owner_case(db[0]);control(pilot,'RESUME',0)
    core=service(db[1]);original=core.store.commit_guarded
    def late(*args):
        control(pilot,'PAUSE',1)
        return original(*args)
    core.store.commit_guarded=late
    with pytest.raises(CoreUnavailable):core.execute('EVALUATE',row['request_id'],token,'new',CoreEvaluate(expected_version=0,case_input=_c01_case()))
    with db[0].connect() as c:assert c.execute(text('SELECT count(*) FROM core_commands WHERE request_id=:r'),{'r':row['request_id']}).scalar_one()==0

def test_b12_replay_rechecks_authority_while_paused(db,pilot):
    row,token,owner=owner_case(db[0]);control(pilot,'RESUME',0)
    core=service(db[1]);p=CoreEvaluate(expected_version=0,case_input=_c01_case())
    first=core.execute('EVALUATE',row['request_id'],token,'first',p)
    control(pilot,'PAUSE',1)
    assert core.execute('EVALUATE',row['request_id'],token,'first',p)==first
    with pytest.raises(CoreUnavailable):core.execute('EVALUATE',row['request_id'],token,'second',p)
    with db[0].begin() as c:c.execute(text('UPDATE case_principals SET revoked=true WHERE principal_id=:id'),{'id':owner})
    with pytest.raises(Exception):core.execute('EVALUATE',row['request_id'],token,'first',p)

def test_b12_control_retry_and_conflict(db,pilot):
    r=control(pilot,'RESUME',0,'same')
    assert control(pilot,'RESUME',0,'same')==r
    with pytest.raises(BackendError,match='CONFLICT'):control(pilot,'PAUSE',0,'same')
    assert pilot[0].status(pilot[1])['epoch']==1

@pytest.mark.parametrize('scope',[(),('OPS_READ',)])
def test_b12_read_only_cannot_control(db,pilot,scope):
    token,_=operator(db,scope)
    with pytest.raises(BackendError,match='FORBIDDEN'):pilot[0].control(token,'x',PilotControl(action='RESUME',expected_epoch=0,reason_code='TEST'))

def test_b12_incident_requires_verified_close(db,pilot):
    control(pilot,'PAUSE',0)
    svc,token,_=pilot
    r=svc.incident(token,'open',PilotIncident(reason_code='TEST'))
    with pytest.raises(BackendError,match='CONFLICT'):svc.incident(token,'close',PilotIncident(state='RESOLVED',expected_revision=1,reason_code='TEST'),r['incident_id'])
    q=svc.incident(token,'contain',PilotIncident(state='CONTAINED',expected_revision=1,reason_code='TEST'),r['incident_id'])
    with pytest.raises(BackendError,match='CONFLICT'):svc.incident(token,'unverified',PilotIncident(state='RESOLVED',expected_revision=2,reason_code='TEST'),r['incident_id'])
    z=svc.incident(token,'verified',PilotIncident(state='RESOLVED',expected_revision=2,reason_code='TEST',evidence_ref='a'*64),r['incident_id'])
    assert z['state']=='RESOLVED' and z['revision']==3

def test_b12_runtime_cannot_edit_journal(db,pilot):
    with db[1].begin() as c:
        with pytest.raises(DBAPIError):c.exec_driver_sql("UPDATE pilot_state SET state='RUNNING'")

def test_b12_pause_blocks_intake(db,pilot):
    control(pilot,'PAUSE',0)
    with pytest.raises(DBAPIError):owner_case(db[0])


def test_b12_batch_pause_claim_and_late_finish(db,pilot):
    from tests.test_b08_batch_postgres import setup_batch
    store,svc,receipt,token,owner=setup_batch(db)
    control(pilot,'RESUME',0)
    claim=store.claim();assert claim['job_id']==receipt.job_id
    control(pilot,'PAUSE',1)
    with pytest.raises(BackendError):store.finish(claim,'COMPLETED',None,{'sample':'metadata'},None)
    control(pilot,'RESUME',2)
    with pytest.raises(BackendError):store.finish(claim,'COMPLETED',None,{'sample':'metadata'},None)
    svc.access(token,receipt.job_id,'CANCEL')

def test_b12_startup_pauses_and_changes_epoch(db,pilot):
    control(pilot,'RESUME',0)
    PostgresPilotOperationsStore(db[1]).initialize()
    r=pilot[0].status(pilot[1]);assert r['state']=='PAUSED' and r['epoch']==2

def test_b12_summary_empty(db,pilot):
    r=pilot[0].summary(pilot[1]);assert r['summary']['quality']=='NOT_MEASURED'
    assert r['summary']['sample_count']==0 and r['summary']['unexpected_error_rate'] is None


@pytest.mark.parametrize('change',["revoked=true","expires_at=clock_timestamp()-interval '1 second'"])
def test_b12_authority_checked_before_control_replay(db,pilot,change):
    control(pilot,'RESUME',0,'authority')
    with db[0].begin() as c:c.execute(text('UPDATE case_principals SET '+change+' WHERE principal_id=CAST(:id AS uuid)'),{'id':pilot[2]})
    with pytest.raises(BackendError,match='FORBIDDEN'):control(pilot,'RESUME',0,'authority')

def test_b12_expired_lease_blocks_mutation(db,pilot):
    import time
    row,token,_=owner_case(db[0]);control(pilot,'RESUME',0,seconds=1)
    time.sleep(1.05)
    assert pilot[0].status(pilot[1])['state']=='PAUSED'
    with pytest.raises(CoreUnavailable):service(db[1]).execute('EVALUATE',row['request_id'],token,'after-lease',CoreEvaluate(expected_version=0,case_input=_c01_case()))

def test_b12_read_delete_history_while_paused(db,pilot):
    from eng01.application import CaseAccessService,CoreMissing
    from eng01.infrastructure.verification_pilot import PilotVerificationStore
    row,token,_=owner_case(db[0]);control(pilot,'RESUME',0)
    core=service(db[1]);payload=CoreEvaluate(expected_version=0,case_input=_c01_case())
    first=core.execute('EVALUATE',row['request_id'],token,'history',payload)
    control(pilot,'PAUSE',1)
    assert core.execute('READ',row['request_id'],token)==first
    assert core.timeline(row['request_id'],token).receipt==first
    CaseAccessService(PilotVerificationStore(lambda:db[1])).execute('DELETE',token,row['request_id'])
    with pytest.raises(CoreMissing):core.execute('READ',row['request_id'],token)
    with db[0].connect() as c:assert c.execute(text("SELECT count(*) FROM pilot_events WHERE action='DELETE_CASE'")).scalar_one()==1

def test_b12_erasure_event_rolls_back_with_delete(db,pilot):
    control(pilot,'RESUME',0);row,token,_=owner_case(db[0])
    with db[0].connect() as c:
        trans=c.begin();c.execute(text('DELETE FROM analysis_requests WHERE request_id=:r'),{'r':row['request_id']});trans.rollback()
        assert c.execute(text('SELECT 1 FROM analysis_requests WHERE request_id=:r'),{'r':row['request_id']}).first()
        assert c.exec_driver_sql("SELECT count(*) FROM pilot_events WHERE action='DELETE_CASE'").scalar_one()==0


def test_b12_intake_old_epoch_cannot_commit_after_resume(db,pilot):
    from tests.test_core_021_postgres import owner_case
    from eng01.application import CaseAssessmentService,AnalysisService,VerifyUnavailable
    from eng01.infrastructure.verification_pilot import PilotVerificationStore
    from eng01.contracts import AssessmentCreate
    row,token,_=owner_case(db[0]);control(pilot,'RESUME',0)
    class Interrupted:
        def execute(self,request):
            control(pilot,'PAUSE',1);control(pilot,'RESUME',2)
            return AnalysisService().execute(request)
    svc=CaseAssessmentService(PilotVerificationStore(lambda:db[1]),Interrupted())
    with pytest.raises(VerifyUnavailable):svc.execute(token,AssessmentCreate(text='Synthetic investment message '*20),'interrupted')
