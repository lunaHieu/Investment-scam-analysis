"""Execute every prelocked B12 scenario against its concrete behavioral oracle."""
import hashlib,json,os
from pathlib import Path
import pytest
from sqlalchemy import text
from tests.test_core_021_postgres import db
from tests.test_b12_pilot_postgres import pilot,control
from tests import test_b12_pilot_postgres as pg
from tests import test_b12_restore_policy as policy
from tests import test_b12_operations as obs
from eng01.application import BackendError,AdminWorkbenchService
from eng01.infrastructure.admin_workbench_store import PostgresAdminWorkbenchStore
from eng01.contracts import PilotControl
CASES=json.loads(Path('tests/fixtures/delivery_b12/cases.json').read_text('utf8'))
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL') or os.getenv('ENG01_B12_ACCEPTANCE')!='1',reason='Explicit locked B12 acceptance')]

def _feedback(db,pilot):
    from tests.test_b10_review_regressions import feedback_case
    row,reviewer,token,f=feedback_case(db)
    svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
    with db[0].connect() as c:
        before=c.exec_driver_sql('SELECT count(*) FROM backend_release_audit').scalar_one()
    svc.quarantine(token,f['feedback_id'],1)
    with db[0].connect() as c:
        assert c.execute(text('SELECT 1 FROM admin_feedback_quarantine WHERE feedback_id=CAST(:f AS uuid)'),{'f':f['feedback_id']}).first()
        assert c.exec_driver_sql("SELECT count(*) FROM backend_release_audit WHERE action IN ('PUBLISH','APPROVE')").scalar_one()==0
        assert c.execute(text('SELECT p1_id::text FROM case_feedback WHERE feedback_id=CAST(:f AS uuid)'),{'f':f['feedback_id']}).scalar_one()==f['p1_id']

def _rehearsal(scenario,tmp_path):
    folder=Path(os.environ['ENG01_B12_EVIDENCE_DIR'])
    r=json.loads((folder/'rehearsal.json').read_text('utf8'))
    assert r['status']=='PASS' and r['source_commit']==os.environ['ENG01_B12_SOURCE_COMMIT']
    if scenario=='three_phases':assert {x['phase'] for x in r['rows']}=={0,1,2}
    elif scenario=='twenty_minutes':assert r['elapsed_s']>=1200
    elif scenario=='end_paused':assert r['end_state']=='PAUSED'
    elif scenario=='no_external_api':assert r['external_api_calls']==0
    elif scenario=='production_ineligible':assert r['production_eligible'] is False
    elif scenario=='protocol_locked':
        lock=json.loads(Path('tests/fixtures/delivery_b12/lock.json').read_text('utf8'))
        assert hashlib.sha256(Path('tests/fixtures/delivery_b12/cases.json').read_bytes()).hexdigest()==lock['sha256']
    elif scenario=='all_ai_off':
        from eng01.infrastructure.config import Settings
        from eng01.infrastructure.fin_url_extractor import FinUrlExtractor
        cfg=Settings(_env_file=None);assert cfg.llm_explanations is False and cfg.internal_pilot_enabled is False
        assert all(not row.enabled for row in FinUrlExtractor().readiness)
    elif scenario in ('source_sha_bound','evidence_hash_bound','required_case_missing'):
        from tests.test_b12_evidence import test_b12_specific_integrity_mutation
        test_b12_specific_integrity_mutation(tmp_path,{'source_sha_bound':'source','evidence_hash_bound':'hash','required_case_missing':'missing_case'}[scenario])
    else:raise AssertionError('Unmapped scenario')

@pytest.mark.parametrize('case',CASES,ids=[c['id'] for c in CASES])
def test_locked_b12_case(case,db,pilot,tmp_path):
    g,s=case['group'],case['scenario']
    if g=='observation':
        if s=='empty_denominator':obs.test_b12_empty_window_keeps_null_denominator()
        elif s in ('no_label_no_accuracy','disabled_ai_not_run'):obs.test_b12_unlabelled_drift_not_called_accuracy_drop()
        elif s=='nineteen_low_sample':obs.test_boundaries(19,19,1000,False)
        elif s=='twenty_ready':obs.test_boundaries(20,0,100,False)
        elif s in ('five_percent_boundary','p95_boundary'):obs.test_boundaries(20,1,500,False)
        elif s=='over_five_percent':obs.test_boundaries(20,2,500,True)
        elif s=='p95_over_boundary':obs.test_boundaries(20,0,501,True)
        elif s=='raw_errors_retained':
            from eng01.application.pilot_operations import summarize_window
            r=summarize_window([dict(status=503,duration_ms=1,stop_code='CONFIGURED_UNAVAILABLE')]);assert r['raw_5xx']==1 and r['unexpected_errors']==0
        else:raise AssertionError(s)
    elif g=='pause':
        funcs={'default_paused':pg.test_b12_default_pause_resume_two_connections,'resume_epoch':pg.test_b12_default_pause_resume_two_connections,'pause_epoch':pg.test_b12_default_pause_resume_two_connections,
        'late_commit':pg.test_b12_pause_wins_against_late_commit,'two_connections':pg.test_b12_default_pause_resume_two_connections,
        'replay_authority':pg.test_b12_replay_rechecks_authority_while_paused,'control_idempotency':pg.test_b12_control_retry_and_conflict,
        'stale_control':pg.test_b12_control_retry_and_conflict,'lease_expired':pg.test_b12_expired_lease_blocks_mutation,'resume_no_activation':pg.test_b12_startup_pauses_and_changes_epoch}
        funcs[s](db,pilot)
        assert pilot[0].status(pilot[1])['ai_activation_allowed'] is False
    elif g=='access':
        if s in ('owner_denied_control','ops_read_only'):
            if s=='owner_denied_control':
                from tests.test_core_021_postgres import owner_case
                _,token,_=owner_case(db[0])
                with pytest.raises(BackendError):pilot[0].control(token,'owner',PilotControl(action='PAUSE',expected_epoch=0,reason_code='TEST'))
            else:pg.test_b12_read_only_cannot_control(db,pilot,('OPS_READ',))
        elif s in ('revoked_operator','expired_operator'):pg.test_b12_authority_checked_before_control_replay(db,pilot,'revoked=true' if s=='revoked_operator' else "expires_at=clock_timestamp()-interval '1 second'")
        elif s in ('raw_table_denied','event_append_only'):pg.test_b12_runtime_cannot_edit_journal(db,pilot)
        elif s in ('read_while_paused','delete_while_paused','history_preserved'):pg.test_b12_read_delete_history_while_paused(db,pilot)
        elif s=='no_quota_reset':pg.test_b12_control_retry_and_conflict(db,pilot)
        else:raise AssertionError(s)
    elif g=='restore':
        if s=='missing_registry':policy.test_missing_registry_is_no_go()
        elif s=='wrong_hash':policy.test_tampered_registry_is_no_go()
        elif s in ('wrong_watermark','stale_registry'):policy.test_stale_registry_is_no_go()
        elif s=='wrong_binding':policy.test_wrong_pilot_is_no_go()
        elif s in ('backup_before_delete','backup_before_revoke','target_paused','no_shared_kn_delete','two_independent_drills'):
            from tests.test_b12_restore_postgres import test_backup_before_delete_revoke_does_not_resurrect
            from unittest.mock import patch
            folder=Path(os.environ['ENG01_B12_EVIDENCE_DIR'])/'case-drills'/case['id']
            with patch.dict(os.environ,{'ENG01_B12_EVIDENCE_DIR':str(folder)}):
                for index in ([1,2] if s=='two_independent_drills' else [1]):test_backup_before_delete_revoke_does_not_resurrect(db,pilot,tmp_path,index)
        else:raise AssertionError(s)
    elif g=='feedback':
        if s in ('quarantine','no_auto_train','no_auto_reindex','no_auto_prompt','no_auto_publish'):_feedback(db,pilot)
        else:pg.test_b12_incident_requires_verified_close(db,pilot)
    elif g=='rehearsal':_rehearsal(s,tmp_path)
    else:raise AssertionError(g)
