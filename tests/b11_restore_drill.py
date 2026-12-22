"""Two independent backups into fresh DBs within the invocation-owned test container."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from time import perf_counter, sleep
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text
from eng01.application import CoreMissing,CaseAccessService
from eng01.contracts import CoreEvaluate
from eng01.infrastructure.verification_pilot import PilotVerificationStore
from tests.test_core_021_postgres import owner_case
from tests.test_core_024_reference import reported
from tests.test_b08_runtime_postgres import bound


def run_drills(db,indices=(1,2)):
    container=os.environ.get('ENG01_TEST_CONTAINER','')
    if not re.fullmatch('eng01-core021-[a-f0-9]{32}',container):raise ValueError('Owned container required')
    docker=['docker','--host','npipe:////./pipe/dockerDesktopLinuxEngine']
    owner=subprocess.check_output(docker+['inspect','--format','{{index .Config.Labels "eng01.test-owner"}}',container],text=True).strip()
    if owner!=container:raise ValueError('Container ownership mismatch')
    results=[]
    for index in indices:
        start=perf_counter();items={}
        for kind in ('live','revoked','deleted','expired'):
            row,token,actor=owner_case(db[0],ttl=1.3 if kind=='expired' else 590);body=CoreEvaluate(expected_version=0,case_input=reported())
            first=bound(db[1]).execute('EVALUATE',row['request_id'],token,'restore-start',body)
            items[kind]=(row,token,actor,body,first)
        with db[0].begin() as c:
            c.execute(text('UPDATE case_principals SET revoked=true WHERE principal_id=CAST(:p AS uuid)'),{'p':items['revoked'][2]})
        CaseAccessService(PilotVerificationStore(lambda:db[1])).execute('DELETE',items['deleted'][1],items['deleted'][0]['request_id'])
        sleep(1.35)  # Respect immutable original TTL; never rewrite it for a drill.
        ids=[value[0]['request_id'] for value in items.values()]
        def snapshot(engine):
            with engine.connect() as c:
                return c.execute(text('SELECT request_id,snapshot FROM core_sessions WHERE request_id=ANY(:ids) ORDER BY request_id'),{'ids':ids}).all()
        before=snapshot(db[0]);before_hash=hashlib.sha256(repr(before).encode()).hexdigest()
        dump=subprocess.run(docker+['exec',container,'pg_dump','-U','eng01','-Fc','-d',db[0].url.database],capture_output=True,check=True,timeout=60).stdout
        name='eng01_verify_test_restore_'+uuid4().hex
        master=create_engine(db[0].url.set(database='postgres'),isolation_level='AUTOCOMMIT',hide_parameters=True)
        restored=runtime=None;created=False
        try:
            with master.connect() as c:c.exec_driver_sql('CREATE DATABASE '+name)
            created=True
            subprocess.run(docker+['exec','-i',container,'pg_restore','-U','eng01','--exit-on-error','-d',name],input=dump,capture_output=True,check=True,timeout=60)
            restored=create_engine(db[0].url.set(database=name),hide_parameters=True)
            runtime=create_engine(db[1].url.set(database=name),hide_parameters=True)
            after=snapshot(restored)
            assert before==after
            svc=bound(runtime)
            row,token,_,body,first=items['live']
            assert svc.execute('READ',row['request_id'],token)==first
            assert svc.execute('EVALUATE',row['request_id'],token,'restore-start',body)==first
            assert svc.timeline(row['request_id'],token).receipt==first
            for kind in ('expired','revoked','deleted'):
                row,token,*_=items[kind]
                with pytest.raises(CoreMissing):svc.execute('READ',row['request_id'],token)
            with restored.connect() as c:
                assert c.execute(text('SELECT count(*) FROM core_commands WHERE request_id=:r'),{'r':items['live'][0]['request_id']}).scalar_one()==1
                migration=c.exec_driver_sql('SELECT version_num FROM alembic_version').scalar_one()
            results.append(dict(drill=index,status='PASS',elapsed_s=perf_counter()-start,
                snapshot_sha256=before_hash,dump_sha256=hashlib.sha256(dump).hexdigest(),migration=migration,
                checks=['live_read','exact_replay','history','expired_denied','revoked_denied','deleted_denied','no_duplicate_command','snapshot_equal']))
        finally:
            if runtime is not None:runtime.dispose()
            if restored is not None:restored.dispose()
            if created:
                assert re.fullmatch('eng01_verify_test_restore_[a-f0-9]{32}',name)
                with master.connect() as c:c.exec_driver_sql('DROP DATABASE '+name)
            master.dispose()
    folder=Path(os.getenv('ENG01_B11_EVIDENCE_DIR','reports/local/b11'))
    folder.mkdir(parents=True,exist_ok=True)
    (folder/('restore-'+''.join(map(str,indices))+'.json')).write_text(json.dumps({'source_commit':os.getenv('ENG01_B11_SOURCE_COMMIT','DEVELOPMENT_NOT_ACCEPTANCE'),'drills':results},indent=2)+'\n',encoding='utf8')
    return results
