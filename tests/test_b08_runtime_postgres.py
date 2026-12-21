import os
from hashlib import sha256
import pytest
from eng01.application import b06_service,CoreConflict,CoreMissing
from eng01.contracts import CoreEvaluate
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from eng01.infrastructure.runtime_binding import ReleaseBoundCoreStore
from tests.test_b08_capabilities import manifest
from tests.test_core_021_postgres import db,owner_case
from tests.test_core_020_b2_b3 import _c01_case
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B08 DB')]
def bound(runtime,release=None):return b06_service(ReleaseBoundCoreStore(PostgresCoreSessionStore(runtime),release or manifest()))
def test_release_binding_survives_restart_and_rejects_changed_profile(db):
    row,token,_=owner_case(db[0]);body=CoreEvaluate(expected_version=0,case_input=_c01_case())
    first=bound(db[1]).execute('EVALUATE',row['request_id'],token,'first',body)
    assert bound(db[1]).execute('READ',row['request_id'],token)==first
    assert bound(db[1]).execute('EVALUATE',row['request_id'],token,'first',body)==first
    with pytest.raises(CoreConflict):bound(db[1],manifest().model_copy(update={'policy_version':'other'})).execute('READ',row['request_id'],token)
    with pytest.raises(CoreMissing):bound(db[1]).execute('READ',row['request_id'],'wrong')
def test_binding_cannot_bypass_expiry_or_stale_revision(db):
    from sqlalchemy import text
    row,token,_=owner_case(db[0]);svc=bound(db[1]);body=CoreEvaluate(expected_version=0,case_input=_c01_case())
    svc.execute('EVALUATE',row['request_id'],token,'first',body)
    with pytest.raises(CoreConflict):svc.execute('EVALUATE',row['request_id'],token,'new',body)
    with db[0].begin() as c:c.execute(text("UPDATE case_principals SET expires_at=clock_timestamp()-interval '1 second' WHERE credential_sha256=:h"),{'h':sha256(token.encode()).hexdigest()})
    with pytest.raises(CoreMissing):svc.execute('READ',row['request_id'],token)
