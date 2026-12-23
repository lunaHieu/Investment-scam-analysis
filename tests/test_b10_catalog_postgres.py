import os
from uuid import uuid4
import pytest
from sqlalchemy import text
from tests.test_core_021_postgres import db
from tests.test_b08_release_admin_postgres import operator
from eng01.application import AdminWorkbenchService,BackendError
from eng01.infrastructure.admin_workbench_store import PostgresAdminWorkbenchStore
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B10 DB')]
def test_catalog_compare_snapshot_and_revoke(db):
    token,actor=operator(db);svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
    names=['p'+uuid4().hex for _ in range(2)]
    for name,high in zip(names,[60,80]):
        record=dict(kind='policy',id=name,provenance='SYNTHETIC',rights_record='Own fixture',metadata=dict(medium=30,high=high))
        assert svc.register(token,record)['id']==name
        assert svc.register(token,record)['id']==name
    result=svc.compare(token,dict(first=names[0],second=names[1],score=70.,idempotency_key='one'))
    assert result['levels']==['HIGH','MEDIUM']
    query=dict(section='catalog',kind='policy')
    page=svc.query(token,query)
    svc.register(token,dict(kind='policy',id='third',provenance='SYNTHETIC',rights_record='Own fixture',metadata=dict(medium=30,high=70)))
    assert svc.query(token,{**query,'snapshot_id':page['snapshot_id']})==page
    with db[0].begin() as c:c.execute(text("DELETE FROM backend_actor_grants WHERE principal_id=CAST(:a AS uuid) AND scope='OPS_READ'"),{'a':actor})
    with pytest.raises(BackendError,match='FORBIDDEN'):svc.query(token,{**query,'snapshot_id':page['snapshot_id']})
