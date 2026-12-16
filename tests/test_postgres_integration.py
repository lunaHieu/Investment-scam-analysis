"""Actual PostgreSQL constraints, using synthetic rows rolled back after each test."""

import os
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

from eng01.infrastructure.postgres import make_engine, check_database
from eng01.infrastructure.config import Settings, settings_for
from tests.db_support import insert_p1

pytestmark = [pytest.mark.integration,
              pytest.mark.skipif(os.getenv('ENG01_TEST_DATABASE') != '1', reason='Enable ENG01_TEST_DATABASE=1 for real PostgreSQL tests')]


@pytest.fixture
def connection():
    isolated_url = os.getenv("ENG01_VERIFY_TEST_ADMIN_URL")
    if isolated_url:
        url = make_url(isolated_url)
        assert url.host == "127.0.0.1" and url.port and url.database.startswith("eng01_verify_test_")
        settings = Settings(_env_file=None, db_host=url.host, db_port=url.port, db_name=url.database,
                            db_user="eng01_migrator", db_password=url.password or "isolated-loopback-test")
    else:
        settings = settings_for("migration")
        assert settings.db_name == "eng01_dev", "Integration fixtures are restricted to eng01_dev"
    assert check_database(settings)['ready']
    engine=make_engine(settings)
    with engine.connect() as conn:
        transaction=conn.begin()
        try:yield conn
        finally:transaction.rollback()
    engine.dispose()


def must_reject(conn,statement,params):
    with pytest.raises(DBAPIError):
        with conn.begin_nested():conn.execute(text(statement),params)


def test_real_database_and_vector(connection):
    assert int(connection.execute(text('SHOW server_version_num')).scalar_one()) >= 150000
    assert connection.execute(text("SELECT '[1,2,3]'::vector <-> '[1,2,4]'::vector")).scalar_one()==1


def test_p1_update_is_rejected(connection):
    _,p1,_=insert_p1(connection)
    must_reject(connection,'UPDATE p1_assessments SET calibrated_risk_score=.99 WHERE p1_id=:p',{'p':p1})
    assert connection.execute(text('SELECT calibrated_risk_score FROM p1_assessments WHERE p1_id=:p'),{'p':p1}).scalar_one()==.5


def test_p2_floor_and_reference_are_enforced(connection):
    _,_,session=insert_p1(connection)
    sql='''INSERT INTO p2_shadow_assessments(p2_id,session_id,p1_score_ref,p2_shadow_score,ctx_policy_version)
       VALUES (:p,:s,:ref,:score,'fixture-ctx')'''
    must_reject(connection,sql,{'p':str(uuid4()),'s':session,'ref':.5,'score':.4})
    must_reject(connection,sql,{'p':str(uuid4()),'s':session,'ref':.4,'score':.7})
    connection.execute(text(sql),{'p':str(uuid4()),'s':session,'ref':.5,'score':.7})


def test_abstained_does_not_receive_p2(connection):
    _,_,session=insert_p1(connection,score=.5,status='ABSTAINED')
    must_reject(connection,"""INSERT INTO p2_shadow_assessments(p2_id,session_id,p1_score_ref,p2_shadow_score,ctx_policy_version)
       VALUES (:p,:s,.5,.7,'synthetic-test-only')""",{'p':str(uuid4()),'s':session})


def test_turn_limit_and_session_request_ownership(connection):
    request,p1,session=insert_p1(connection)
    must_reject(connection,"""INSERT INTO verification_turns(turn_id,session_id,turn_index,target_ctx_rule,question_code,answer_code,fact_observation)
      VALUES (:t,:s,4,'CTX_R01','fixture','YES','{}'::jsonb)""",{'t':str(uuid4()),'s':session})
    another='setup-test-'+uuid4().hex
    connection.execute(text("INSERT INTO analysis_requests(request_id,caller_mode) VALUES (:r,'kltn_workbench')"),{'r':another})
    must_reject(connection,"""INSERT INTO verification_sessions(session_id,request_id,p1_id,session_status,ctx_policy_version,idempotency_key)
      VALUES (:s,:r,:p,'ACTIVE','synthetic-test-only','wrong-request')""",{'s':str(uuid4()),'r':another,'p':p1})


def test_full_text_generation_uses_real_postgres(connection):
    key='setup-test-'+uuid4().hex
    version='draft_'+uuid4().hex
    connection.execute(text("INSERT INTO knowledge_releases(kb_version,prepared_by) VALUES (:v,'fixture-preparer')"),{'v':version})
    connection.execute(text("""INSERT INTO knowledge_base(kb_id,source_id,title,content,kb_version,source_url,source_locator,rights_record,retrieved_at,content_sha256)
      VALUES (:k,'SYNTHETIC_TEST','investment','warning',:v,'https://example.invalid/fixture','fixture','synthetic-only',now(),encode(sha256(convert_to('warning','UTF8')),'hex'))"""),{'k':key,'v':version})
    assert connection.execute(text("SELECT tsv @@ plainto_tsquery('simple','warning') FROM knowledge_base WHERE kb_id=:k"),{'k':key}).scalar_one()
