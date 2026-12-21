"""Restore only into a new DB inside the invocation-owned disposable container."""
import os,re,subprocess
from pathlib import Path
from uuid import uuid4
from sqlalchemy import create_engine,text
from eng01.application import BatchService
from eng01.infrastructure.batch_store import PostgresBatchStore
from tests.test_b08_batch_postgres import setup_batch,BINDING

def restore_drill(db):
    container=os.environ.get('ENG01_TEST_CONTAINER','')
    assert re.fullmatch('eng01-core021-[a-f0-9]{32}',container)
    docker=['docker','--host','npipe:////./pipe/dockerDesktopLinuxEngine']
    owner=subprocess.check_output(docker+['inspect','--format','{{index .Config.Labels "eng01.test-owner"}}',container],text=True).strip()
    assert owner==container
    store,svc,receipt,token,_=setup_batch(db)
    with db[0].begin() as c:c.execute(text("UPDATE batch_jobs SET expires_at=clock_timestamp()-interval '1 second' WHERE job_id=CAST(:j AS uuid)"),{'j':receipt.job_id})
    assert svc.access(token,receipt.job_id)['status']=='EXPIRED'
    dump=subprocess.run(docker+['exec',container,'pg_dump','-U','eng01','-Fc','-d',db[0].url.database],capture_output=True,check=True).stdout
    folder=Path('reports/local/tasks/B08/restore');folder.mkdir(parents=True,exist_ok=True)
    (folder/(uuid4().hex+'.dump')).write_bytes(dump)
    name='eng01_verify_test_restore_'+uuid4().hex
    assert re.fullmatch('eng01_verify_test_restore_[a-f0-9]{32}',name)
    master=create_engine(db[0].url.set(database='postgres'),isolation_level='AUTOCOMMIT',hide_parameters=True)
    restored=None;runtime=None;created=False
    try:
        with master.connect() as c:c.exec_driver_sql('CREATE DATABASE '+name)
        created=True
        result=subprocess.run(docker+['exec','-i',container,'pg_restore','-U','eng01','--clean','--if-exists','--exit-on-error','-d',name],input=dump,capture_output=True)
        (folder/(name+'.stderr')).write_bytes(result.stderr)
        assert result.returncode==0,'Restore failed; sanitized private log recorded'
        restored=create_engine(db[0].url.set(database=name),hide_parameters=True)
        runtime=create_engine(db[1].url.set(database=name),hide_parameters=True)
        service=BatchService(PostgresBatchStore(runtime),BINDING)
        assert service.access(token,receipt.job_id)['rows']==[]
        with restored.begin() as c:
            c.execute(text('SELECT eng01_backend_purge(1000)'))
            assert c.execute(text('SELECT count(*) FROM batch_rows WHERE job_id=CAST(:id AS uuid) AND (raw IS NOT NULL OR result IS NOT NULL)'),{'id':receipt.job_id}).scalar_one()==0
        assert service.access(token,receipt.job_id)['status']=='EXPIRED'
        return 'ACTUAL_PG_DUMP_RESTORE_EXPIRED_DENIED'
    finally:
        if runtime is not None:runtime.dispose()
        if restored is not None:restored.dispose()
        if created:
            assert name.startswith('eng01_verify_test_restore_')
            with master.connect() as c:c.exec_driver_sql('DROP DATABASE '+name)
        master.dispose()
