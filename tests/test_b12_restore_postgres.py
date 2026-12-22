"""Backup precedes erasure; restore must consult current authority outside the dump."""
import hashlib,json,os,re,subprocess,time
from pathlib import Path
from uuid import uuid4
import pytest
from sqlalchemy import create_engine,text
from tests.test_core_021_postgres import db,owner_case,service
from tests.test_b12_pilot_postgres import pilot,control
from eng01.application import CaseAccessService,CoreMissing
from eng01.infrastructure.verification_pilot import PilotVerificationStore
from scripts.reconcile_pilot_restore import export_journal,reconcile_pilot_restore
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B12 PostgreSQL')]

@pytest.mark.parametrize('index',[1,2])
def test_backup_before_delete_revoke_does_not_resurrect(db,pilot,tmp_path,index):
    start=time.perf_counter();epoch=pilot[0].status(pilot[1])['epoch'];control(pilot,'RESUME',epoch)
    deleted,dt,da=owner_case(db[0]);revoked,rt,ra=owner_case(db[0]);live,lt,la=owner_case(db[0])
    # Pin a real session before the backup so wrong profile restoration is observable.
    from tests.test_b08_runtime_postgres import bound
    from tests.test_core_024_reference import reported
    from eng01.contracts import CoreEvaluate
    bound(db[1]).execute('EVALUATE',live['request_id'],lt,'pin',CoreEvaluate(expected_version=0,case_input=reported()))
    # A scoped child credential can be revoked independently of its owner.
    from fastapi.testclient import TestClient
    from tests.test_delivery_b10 import app
    from tests.test_verification_api import provision
    api=TestClient(app(db));child_row,child_token=provision(db[0],api)
    control(pilot,'PAUSE',epoch+1)
    container=os.environ['ENG01_TEST_CONTAINER']
    assert re.fullmatch('eng01-core021-[a-f0-9]{32}',container)
    docker=['docker','--host','npipe:////./pipe/dockerDesktopLinuxEngine']
    assert subprocess.check_output(docker+['inspect','--format','{{index .Config.Labels "eng01.test-owner"}}',container],text=True).strip()==container
    dump=subprocess.run(docker+['exec',container,'pg_dump','-U','eng01','-Fc','-d',db[0].url.database],capture_output=True,check=True,timeout=60).stdout
    revoked_child=api.delete('/api/v1/scam/cases/'+child_row['request_id']+'/verification-token',headers={'Authorization':'Bearer '+child_row['owner'][1]})
    assert revoked_child.status_code==200
    CaseAccessService(PilotVerificationStore(lambda:db[1])).execute('DELETE',dt,deleted['request_id'])
    with db[0].begin() as c:c.execute(text('UPDATE case_principals SET revoked=true WHERE principal_id=CAST(:id AS uuid)'),{'id':ra})
    folder=Path(os.environ.get('ENG01_B12_EVIDENCE_DIR',tmp_path));folder.mkdir(parents=True,exist_ok=True)
    with db[0].connect() as c:kn_count=c.exec_driver_sql('SELECT count(*) FROM knowledge_base').scalar_one()
    journal=export_journal(db[0],folder/f'registry-{index}.json')
    name='eng01_verify_test_restore_'+uuid4().hex
    master=create_engine(db[0].url.set(database='postgres'),isolation_level='AUTOCOMMIT',hide_parameters=True)
    target=None;runtime=None
    try:
        with master.connect() as c:c.exec_driver_sql('CREATE DATABASE '+name)
        subprocess.run(docker+['exec','-i',container,'pg_restore','-U','eng01','--exit-on-error','-d',name],input=dump,capture_output=True,check=True,timeout=60)
        target=create_engine(db[0].url.set(database=name),hide_parameters=True)
        runtime=create_engine(db[1].url.set(database=name),hide_parameters=True)
        with target.connect() as c:
            assert c.execute(text('SELECT count(*) FROM analysis_requests WHERE request_id=:r'),{'r':deleted['request_id']}).scalar_one()==1
            assert not c.execute(text('SELECT revoked FROM case_principals WHERE principal_id=CAST(:p AS uuid)'),{'p':ra}).scalar_one()
        with pytest.raises(ValueError):reconcile_pilot_restore(db[0],target,None,journal['watermark'])
        with target.begin() as c:
            original=c.execute(text('SELECT binding FROM backend_case_bindings WHERE request_id=:r'),{'r':live['request_id']}).scalar_one()
            c.execute(text("UPDATE backend_case_bindings SET binding=binding||'{\"profile\":\"WRONG\"}'::jsonb WHERE request_id=:r"),{'r':live['request_id']})
        with pytest.raises(ValueError,match='pin mismatch'):reconcile_pilot_restore(db[0],target,journal,journal['watermark'])
        with target.begin() as c:c.execute(text('UPDATE backend_case_bindings SET binding=CAST(:b AS jsonb) WHERE request_id=:r'),{'r':live['request_id'],'b':json.dumps(original)})
        result=reconcile_pilot_restore(db[0],target,journal,journal['watermark'])
        with target.connect() as c:
            assert not c.execute(text('SELECT 1 FROM analysis_requests WHERE request_id=:r'),{'r':deleted['request_id']}).first()
            assert c.execute(text('SELECT revoked FROM case_principals WHERE principal_id=CAST(:p AS uuid)'),{'p':ra}).scalar_one()
            assert c.exec_driver_sql('SELECT state FROM pilot_state').scalar_one()=='PAUSED'
            assert c.execute(text('SELECT eng01_live_verify_request(:h)'),{'h':hashlib.sha256(child_token.encode()).hexdigest()}).scalar_one() is None
            assert c.exec_driver_sql('SELECT count(*) FROM knowledge_base').scalar_one()==kn_count
            assert c.execute(text('SELECT 1 FROM analysis_requests WHERE request_id=:r'),{'r':live['request_id']}).first()
        elapsed=time.perf_counter()-start;assert elapsed<1800
        (folder/f'restore-{index}.json').write_text(json.dumps({**result,'readiness':result['status'],'status':'PASS','index':index,'elapsed_s':elapsed,'dump_sha256':hashlib.sha256(dump).hexdigest(),'source_commit':os.getenv('ENG01_B12_SOURCE_COMMIT','DEVELOPMENT')},indent=2)+'\n')
    finally:
        if runtime:runtime.dispose()
        if target:target.dispose()
        assert re.fullmatch('eng01_verify_test_restore_[a-f0-9]{32}',name)
        with master.connect() as c:c.exec_driver_sql('DROP DATABASE '+name)
        master.dispose()
