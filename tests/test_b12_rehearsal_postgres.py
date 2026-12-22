"""Twenty-minute localhost rehearsal. Never substitute simulated elapsed time."""
import hashlib,json,os,time
from pathlib import Path
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from tests.test_core_021_postgres import db,owner_case
from tests.test_b12_pilot_postgres import pilot
from tests.test_b08_batch_postgres import setup_batch,worker
from eng01.bootstrap import create_application
from eng01.infrastructure.config import Settings
pytestmark=[pytest.mark.integration,pytest.mark.skipif(os.getenv('ENG01_B12_REHEARSAL')!='1' or not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Explicit twenty minute B12 rehearsal')]

def test_b12_twenty_minute_rehearsal(db,pilot):
    folder=Path(os.environ['ENG01_B12_EVIDENCE_DIR']);folder.mkdir(parents=True,exist_ok=True)
    token=pilot[1];u=db[1].url
    app=create_application(settings_override=Settings(_env_file=None,db_host=u.host,db_port=u.port,db_name=u.database,db_user=u.username,db_password=u.password,
        internal_pilot_enabled=True,backend_admin_enabled=True,batch_enabled=True,agent_verification=True,core_sessions=True,agent_knowledge_preview=False))
    operations=[]
    rows=[];started=time.monotonic();incident=None;contained=None;phase=-1
    h={'Authorization':'Bearer '+token}
    with TestClient(app) as client:
        def command(action):
            current=client.get('/internal/v1/pilot/status',headers=h).json()
            r=client.post('/internal/v1/pilot/control',headers={**h,'Idempotency-Key':uuid4().hex},json={'action':action,'expected_epoch':current['epoch'],'reason_code':'REHEARSAL','lease_seconds':1800})
            assert r.status_code==200,r.text
            return r.json()
        command('RESUME')
        from tests.test_b10_review_regressions import feedback_case
        from eng01.application import AdminWorkbenchService,CaseAccessService
        from eng01.infrastructure.admin_workbench_store import PostgresAdminWorkbenchStore
        from eng01.infrastructure.verification_pilot import PilotVerificationStore
        feedback_row,reviewer,review_token,feedback=feedback_case(db)
        AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1])).quarantine(review_token,feedback['feedback_id'],1)
        batch_store,batch_service,batch,batch_token,_=setup_batch(db)
        assert worker(db,batch_store).tick()
        row,owner,_=owner_case(db[0])
        from tests.b12_case_flow import run_case_flow
        flow=run_case_flow(client,owner)
        operations.append(dict(action='INTAKE_CORE_CONTEXT_HISTORY',elapsed_s=time.monotonic()-started,phase=0,result=flow))
        from tests.test_b12_pilot_browser import run_pilot_browser
        browser_proof=run_pilot_browser(db,preserve_pilot=True)
        command('RESUME')
        operations.append(dict(action='BROWSER_PAUSE_RESUME',elapsed_s=time.monotonic()-started,phase=0,evidence=os.path.relpath(browser_proof['artifact'],folder),sha256=browser_proof['sha256']))
        operations.append(dict(action='FEEDBACK_QUARANTINED',elapsed_s=time.monotonic()-started,phase=0))
        operations.append(dict(action='WORKER_COMMITTED',elapsed_s=time.monotonic()-started,phase=0))
        for tick in range(121):
            target=started+tick*10
            while time.monotonic()<target:time.sleep(max(0,min(.1,target-time.monotonic())))
            elapsed=time.monotonic()-started
            current_phase=0 if tick<30 else 1 if tick<60 else 2
            if current_phase!=phase:
                phase=current_phase
                if phase==1:
                    opened=client.post('/internal/v1/pilot/incidents',headers={**h,'Idempotency-Key':'rehearsal-incident'},json={'reason_code':'CONTROLLED_PAUSE'})
                    assert opened.status_code==200;incident=opened.json()
                    command('PAUSE')
                    blocked=client.post('/api/v1/scam/case-assessments',headers={'Authorization':'Bearer '+owner,'Idempotency-Key':'paused-intake'},json={'text':'New synthetic intake '*20})
                    assert blocked.status_code==503,blocked.text
                    operations.append(dict(action='PAUSED_ADMISSION_DENIED',elapsed_s=time.monotonic()-started,phase=1,status=blocked.status_code,trace=blocked.headers.get('X-Request-ID')))
                elif phase==2:
                    from tests.test_b12_restore_postgres import test_backup_before_delete_revoke_does_not_resurrect
                    from unittest.mock import patch
                    with patch.dict(os.environ,{'ENG01_B12_EVIDENCE_DIR':str(folder/'recovery')}):
                        for index in (1,2):test_backup_before_delete_revoke_does_not_resurrect(db,pilot,folder,index)
                    operations.append(dict(action='OLD_BACKUP_RESTORE_AFTER_DELETE_AND_TOKEN_REVOKE',elapsed_s=time.monotonic()-started,phase=2,evidence=[{'path':f'recovery/restore-{i}.json','sha256':hashlib.sha256((folder/f'recovery/restore-{i}.json').read_bytes()).hexdigest()} for i in (1,2)]))
                    CaseAccessService(PilotVerificationStore(lambda:db[1])).execute('DELETE',owner,row['request_id'])
                    contained=client.post('/internal/v1/pilot/incidents/'+incident['incident_id']+'/transitions',headers={**h,'Idempotency-Key':'rehearsal-contain'},json={'reason_code':'CONTAINED','expected_revision':1,'state':'CONTAINED'})
                    assert contained.status_code==200
                    resolved=client.post('/internal/v1/pilot/incidents/'+incident['incident_id']+'/transitions',headers={**h,'Idempotency-Key':'rehearsal-resolve'},json={'reason_code':'VERIFIED','expected_revision':2,'state':'RESOLVED','evidence_ref':hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()})
                    assert resolved.status_code==200
                    command('RESUME')
            probe=client.get('/internal/v1/pilot/status',headers=h)
            assert probe.status_code==200
            assert probe.json()['state']==('PAUSED' if phase==1 else 'RUNNING')
            rows.append(dict(tick=tick,elapsed_s=elapsed,phase=phase,status=probe.status_code,state=probe.json()['state'],trace=probe.headers.get('X-Request-ID'),trace_status=probe.headers.get('X-Trace-Status','AVAILABLE')))
            (folder/'rehearsal-progress.json').write_text(json.dumps({'source_commit':os.environ.get('ENG01_B12_SOURCE_COMMIT'),'rows':rows},indent=2)+'\n')
        end=command('PAUSE')
        assert time.monotonic()-started>=1200 and end['state']=='PAUSED'
        result=dict(source_commit=os.environ.get('ENG01_B12_SOURCE_COMMIT'),elapsed_s=time.monotonic()-started,phases=[300,300,600],rows=rows,end_state='PAUSED',status='PASS',operations=operations,automation=True,human_participants=0,external_api_calls=0,production_eligible=False)
        (folder/'rehearsal.json').write_text(json.dumps(result,indent=2)+'\n')
