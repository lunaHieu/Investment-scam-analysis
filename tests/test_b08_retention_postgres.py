import os
from datetime import datetime,timedelta,timezone
from uuid import uuid4
import pytest
from sqlalchemy import text
from eng01.application import OperationsService,BackendError
from eng01.infrastructure.operation_store import PostgresOperationStore
from tests.test_core_021_postgres import db
from tests.test_b08_release_admin_postgres import operator
from tests.test_b08_batch_postgres import setup_batch,worker
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B08 DB')]
def test_operations_filters_empty_denominator_and_sanitized_trace(db):
    token,_=operator(db);store=PostgresOperationStore(db[1]);ops=OperationsService(store)
    route='/b08-test-'+uuid4().hex
    assert ops.execute(token,{'route':route})['error_rate'] is None
    for status in [200,422,503]:store.observe(credential=token,trace_id=str(uuid4()),method='GET',route=route,status=status,duration_ms=12.5)
    values=ops.execute(token,{'route':route})
    assert values['total']==3 and values['errors']==1 and len(values['items'])==3 and values['error_rate']==1/3
    assert ops.execute(token,{'route':route,'status':503})['total']==1
    assert ops.execute(token,{'trace_id':values['items'][0]['trace_id']})['total']==1
    assert all(set(row)=={'trace_id','method','route','status','duration_ms','created_at','release_id','snapshot_hash','state_version','stop_code','phase'} for row in values['items'])
    with pytest.raises(BackendError):ops.execute('bad',{})
def test_expired_payload_and_metadata_purge(db):
    store,service,receipt,token,_=setup_batch(db)
    with db[0].begin() as c:
        c.execute(text("UPDATE batch_jobs SET expires_at=clock_timestamp()-interval '1 second' WHERE job_id=CAST(:j AS uuid)"),{'j':receipt.job_id})
        result=c.execute(text('SELECT eng01_backend_purge(100)')).scalar_one()
    assert result['batch_rows_purged']>=1
    assert service.access(token,receipt.job_id)['status']=='EXPIRED'
    with db[0].connect() as c:assert c.execute(text('SELECT count(*) FROM batch_rows WHERE job_id=CAST(:j AS uuid) AND (raw IS NOT NULL OR result IS NOT NULL)'),{'j':receipt.job_id}).scalar_one()==0
def test_upgrade_downgrade_and_function_readiness(db):
    from alembic import command
    from alembic.config import Config
    from sqlalchemy import create_engine
    from eng01.infrastructure.config import Settings
    from eng01.infrastructure.postgres import check_database
    cfg=Config('alembic.ini');migration=create_engine(db[0].url.set(username='eng01_migrator'),hide_parameters=True)
    u=db[1].url;settings=Settings(_env_file=None,db_host=u.host,db_port=u.port,db_name=u.database,db_user=u.username,db_password=u.password,backend_admin_enabled=True,batch_enabled=True)
    assert check_database(settings)['ready']
    try:
        with migration.begin() as c:cfg.attributes['connection']=c;command.downgrade(cfg,'0015_llm_attempt_lookup')
        assert not check_database(settings)['ready']
    finally:
        with migration.begin() as c:cfg.attributes['connection']=c;command.upgrade(cfg,'head')
        migration.dispose()
    assert check_database(settings)['ready']

def test_expired_case_binding_metadata_is_bounded_to_thirty_days(db):
    from tests.test_b08_runtime_postgres import bound
    from tests.test_core_021_postgres import owner_case
    from tests.test_core_020_b2_b3 import _c01_case
    from eng01.contracts import CoreEvaluate
    row,token,_=owner_case(db[0]);request_id=row['request_id']
    bound(db[1]).execute('EVALUATE',request_id,token,'start',CoreEvaluate(expected_version=0,case_input=_c01_case()))
    with db[0].begin() as c:
        c.execute(text("UPDATE backend_case_bindings SET created_at=now()-interval '31 days' WHERE request_id=:r"),{'r':request_id})
        result=c.execute(text('SELECT eng01_backend_purge(1000)')).scalar_one()
        assert result['bindings_deleted']>=1
        assert c.execute(text('SELECT count(*) FROM backend_case_bindings WHERE request_id=:r'),{'r':request_id}).scalar_one()==0
