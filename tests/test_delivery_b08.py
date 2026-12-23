import hashlib,json,os
from pathlib import Path
import pytest
from tests.test_core_021_postgres import db
from tests.b08_confirmation_cases import run
FIX=Path(__file__).parent/'fixtures/delivery_b08'
RAW=(FIX/'confirmation.json').read_text('utf8').replace('\r\n','\n')
CASES=json.loads(RAW)['cases']
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Locked B08 matrix requires dedicated PostgreSQL')]
@pytest.mark.parametrize('case',CASES,ids=[c['id'] for c in CASES])
def test_frozen_b08_case(case,db,record_property):
    assert hashlib.sha256(RAW.encode()).hexdigest()==json.loads((FIX/'lock.json').read_text('utf8'))['gold_sha256_lf']
    detail=run(case,db)
    assert detail and case['expected']=='SAFE'
    record_property('observed',detail)
