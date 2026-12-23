import os,pytest
from fastapi.testclient import TestClient
from tests.test_core_021_postgres import db,owner_case
from tests.test_b12_pilot_postgres import pilot,control
from tests.test_delivery_b10 import app
from tests.b12_case_flow import run_case_flow
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B12 flow')]
def test_b12_real_intake_core_context_history_and_paused_admission(db,pilot):
    _,token,_=owner_case(db[0]);control(pilot,'RESUME',0)
    with TestClient(app(db)) as client:
        proof=run_case_flow(client,token)
        assert proof['history_status']==200
        control(pilot,'PAUSE',1)
        r=client.post('/api/v1/scam/case-assessments',headers={'Authorization':'Bearer '+token,'Idempotency-Key':'blocked-intake'},json={'text':'New synthetic intake '*20})
        assert r.status_code==503,r.text
