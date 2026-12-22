import os
import pytest
from tests.test_core_021_postgres import db
from tests.b11_restore_drill import run_drills

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='B11 owned restore runner')]


@pytest.mark.parametrize('index',[1,2])
def test_independent_restore(db,index):
    result=run_drills(db,indices=(index,))
    assert len(result)==1 and result[0]['drill']==index
    assert result[0]['status']=='PASS' and result[0]['elapsed_s']<=1800
