import os
from datetime import datetime,timedelta,timezone
from uuid import uuid4
import pytest
from sqlalchemy import text
from tests.test_core_021_postgres import db
from tests.test_b08_release_admin_postgres import operator
from eng01.application import AdminWorkbenchService
from eng01.infrastructure.admin_workbench_store import PostgresAdminWorkbenchStore
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='B10 filter snapshot DB')]
def test_time_cohort_error_counts_and_all_export_pages_share_snapshot(db):
    token,_=operator(db);svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]));group=uuid4().hex
    with db[0].begin() as c:
        for n in range(51):c.execute(text("INSERT INTO backend_request_traces(trace_id,method,route,status,duration_ms,traffic_kind) VALUES(CAST(:id AS uuid),'GET',:r,:s,5,'SIMULATED')"),{'id':str(uuid4()),'r':'/b10/'+group,'s':500 if n==0 else 200})
    now=datetime.now(timezone.utc)
    query={'section':'ops','search':group,'cohort':'SIMULATED','from':(now-timedelta(minutes=1)).isoformat(),'until':(now+timedelta(minutes=1)).isoformat()}
    first=svc.query(token,query)
    assert first['total']==51 and len(first['items'])==50 and first['summary']['errors']==1
    with db[0].begin() as c:c.execute(text("INSERT INTO backend_request_traces(trace_id,method,route,status,duration_ms,traffic_kind) VALUES(CAST(:id AS uuid),'GET',:r,200,5,'SIMULATED')"),{'id':str(uuid4()),'r':'/b10/'+group})
    second=svc.query(token,{**query,'snapshot_id':first['snapshot_id'],'offset':50})
    assert second['total']==51 and second['summary']==first['summary'] and len(second['items'])==1
    assert len({i['id'] for i in first['items']+second['items']})==51
    assert svc.query(token,query)['total']==52
    assert svc.query(token,{**query,'cohort':'RUNTIME'})['total']==0
    assert svc.query(token,{**query,'from':(now+timedelta(days=1)).isoformat()})['total']==0

def test_existing_retention_worker_also_purges_admin_query_metadata(db):
    token,_=operator(db);svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
    row=svc.query(token,{'section':'session'})
    with db[0].begin() as c:
        c.execute(text("UPDATE admin_query_snapshots SET expires_at=clock_timestamp()-interval '1 second' WHERE id=CAST(:id AS uuid)"),{'id':row['snapshot_id']})
        result=c.execute(text('SELECT eng01_backend_purge(1000)')).scalar_one()
        assert result['admin_queries_deleted']>=1
        assert c.execute(text('SELECT count(*) FROM admin_query_snapshots WHERE id=CAST(:id AS uuid)'),{'id':row['snapshot_id']}).scalar_one()==0

def test_batch_filtered_export_rechecks_owner(db):
    from tests.test_b08_batch_postgres import setup_batch
    from eng01.application import BackendError
    store,service,job,owner,_=setup_batch(db)
    service.access(owner,job.job_id,'CANCEL')
    assert 'CANCELLED' in service.export(owner,job.job_id,'CANCELLED')
    assert len(service.export(owner,job.job_id,'FAILED').splitlines())==1
    with pytest.raises(BackendError):service.export('foreign',job.job_id,'CANCELLED')
