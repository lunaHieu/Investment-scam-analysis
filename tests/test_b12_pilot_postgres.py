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
    with db[0].connect() as c:assert c.exec_driver_sql('SELECT count(*) FROM core_commands').scalar_one()==0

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
