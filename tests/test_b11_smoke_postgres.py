"""Actual local API, persisted CORE, worker and admin smoke with unavailable models."""
import os
import pytest
from fastapi.testclient import TestClient
from eng01.contracts import CoreEvaluate
from tests.test_core_021_postgres import db, owner_case
from tests.test_delivery_b10 import app
from tests.test_core_024_reference import reported
from tests.test_b08_release_admin_postgres import operator
from tests.test_b08_batch_postgres import setup_batch,worker

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='B11 local candidate smoke')]


def test_candidate_api_worker_history_and_admin(db):
    row,owner,_=owner_case(db[0]);ops,_=operator(db)
    with TestClient(app(db)) as client:
        path=f"/internal/v1/core/cases/{row['request_id']}/session"
        headers={'Authorization':'Bearer '+owner,'Idempotency-Key':'b11-smoke'}
        body=CoreEvaluate(expected_version=0,case_input=reported()).model_dump(mode='json')
        first=client.post(path,headers=headers,json=body)
        assert first.status_code==200
        assert client.get(path,headers=headers).json()==first.json()
        assert client.get(path+'/timeline',headers=headers).status_code==200
        for section in ('ops','sessions','releases'):
            response=client.get('/internal/v1/admin/workspace',headers={'Authorization':'Bearer '+ops},params={'section':section})
            assert response.status_code==200,response.text
        capabilities=client.get('/api/v1/scam/capabilities')
        assert capabilities.status_code==200 and 'capabilities' in capabilities.json()
    store,batch,job,token,_=setup_batch(db)
    assert worker(db,store).tick()
    assert batch.access(token,job.job_id)['rows'][0]['result']
