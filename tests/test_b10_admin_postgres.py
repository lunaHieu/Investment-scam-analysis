import os
import pytest
from tests.test_core_021_postgres import db
from tests.test_b08_release_admin_postgres import operator
from eng01.infrastructure.admin_workbench_store import PostgresAdminWorkbenchStore
from eng01.application import AdminWorkbenchService,BackendError
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B10 PostgreSQL')]

def test_admin_read_grants_catalog_and_empty_metrics(db):
    token,_=operator(db)
    svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
    assert svc.query(token,{'section':'session'})['items'][0]['runtime_mutable'] is False
    for section in ['ops','sessions','agentops','sources','releases','audit','feedback','catalog']:
        result=svc.query(token,{'section':section})
        assert result['total']==len(result['items'])
        assert result['summary']['mean_duration_ms'] is None
    with pytest.raises(BackendError,match='FORBIDDEN'):svc.query('not-a-token',{'section':'session'})
