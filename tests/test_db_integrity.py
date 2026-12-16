"""Fresh isolated PostgreSQL database: migrations, least privilege and concurrency."""
import hashlib
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

import pytest
from alembic.config import Config
from alembic import command
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

from eng01.application.ports import IdempotencyConflict, VerificationConflict
from eng01.infrastructure.config import settings_for
from eng01.infrastructure.postgres import make_engine, check_database
from eng01.infrastructure.retention import sweep
from eng01.infrastructure.verification_store import VerificationStore
from tests.db_support import request_fixture,release_fixture

pytestmark=[pytest.mark.integration,pytest.mark.skipif(os.getenv('ENG01_TEST_DATABASE')!='1',reason='PostgreSQL integration opt-in')]


@pytest.fixture(scope='module')
def database_bundle():
    name='eng01_test_'+uuid4().hex
    assert re.fullmatch(r'eng01_test_[a-f0-9]{32}',name)
    def test_settings(purpose):
        isolated_url = os.getenv("ENG01_VERIFY_TEST_ADMIN_URL")
        if not isolated_url:
            return settings_for(purpose)
        url = make_url(isolated_url)
        assert url.host == "127.0.0.1" and url.port and url.database.startswith("eng01_verify_test_")
        from eng01.infrastructure.config import Settings
        roles = {"admin": url.username, "migration": "eng01_migrator", "runtime": "eng01_app",
                 "maintenance": "eng01_maintenance", "review": "eng01_reviewer"}
        return Settings(_env_file=None, db_host=url.host, db_port=url.port, db_name=url.database,
                        db_user=roles[purpose], db_password=url.password or "isolated-loopback-test")

    admin_settings=test_settings('admin')
    if not os.getenv("ENG01_VERIFY_TEST_ADMIN_URL"):
        assert (admin_settings.db_host,admin_settings.db_port,admin_settings.db_name)==('127.0.0.1',55432,'eng01_dev')
    admin=make_engine(admin_settings);engines={}
    created=False
    try:
        with admin.connect().execution_options(isolation_level='AUTOCOMMIT') as c:
            c.exec_driver_sql(f'CREATE DATABASE {name} OWNER eng01_migrator');created=True
        setup=make_engine(test_settings('admin').model_copy(update={'db_name':name}))
        with setup.begin() as c:c.exec_driver_sql('CREATE EXTENSION vector')
        setup.dispose()
        engines={role:make_engine(test_settings(role).model_copy(update={'db_name':name})) for role in ['migration','runtime','maintenance','review']}
        cfg=Config(str(Path(__file__).parents[1]/'alembic.ini'))
        with engines['migration'].begin() as c:
            cfg.attributes['connection']=c;command.upgrade(cfg,'head')
        yield engines
    finally:
        for engine in engines.values():engine.dispose()
        if created:
            with admin.connect().execution_options(isolation_level='AUTOCOMMIT') as c:
                c.exec_driver_sql(f'DROP DATABASE {name} WITH (FORCE)')
        admin.dispose()


def reject(c,sql,params=None):
    with pytest.raises(DBAPIError) as caught:
        with c.begin_nested():c.execute(text(sql),params or {})
    return getattr(caught.value.orig,'sqlstate',None)


def test_roles_and_runtime_permissions(database_bundle):
    with database_bundle['runtime'].begin() as c:
        flags=c.execute(text('SELECT rolsuper,rolcreatedb,rolcreaterole,rolbypassrls FROM pg_roles WHERE rolname=current_user')).one()
        assert not any(flags)
        assert reject(c,'CREATE TABLE forbidden_runtime_table(id INTEGER)')=='42501'
        assert reject(c,'CREATE TEMP TABLE forbidden_shadow(id INTEGER)')=='42501'
        assert reject(c,'TRUNCATE p1_assessments')=='42501'
        assert reject(c,"UPDATE p1_assessments SET decision_reason='tampered'")=='42501'
        assert reject(c,'DELETE FROM analysis_requests')=='42501'
        assert reject(c,"SELECT eng01_publish_knowledge('missing','actor','hash')")=='42501'
        assert reject(c,"UPDATE knowledge_base SET is_active=TRUE")=='42501'
    with database_bundle['review'].connect() as c:
        assert not c.execute(text("SELECT has_table_privilege(current_user,'analysis_sources','SELECT')")).scalar_one()


def test_lineage_sources_and_immutable_predictions(database_bundle):
    with database_bundle['migration'].begin() as c:
        row=request_fixture(c,make_session=False)
        assert reject(c,'UPDATE model_predictions SET p_calibrated=.9 WHERE prediction_id=:p',{'p':row['prediction_id']})=='55000'
        # The same request already has a P1. Use a second source/prediction request to test pre-insert mismatch.
        other=request_fixture(c,make_session=False)
        # Existing P1 immutable even for owner.
        assert reject(c,"UPDATE p1_assessments SET model_version='different' WHERE p1_id=:p",{'p':other['p1_id']})=='55000'
        assert reject(c,'UPDATE analysis_requests SET expires_at=expires_at+INTERVAL \'1 hour\' WHERE request_id=:r',{'r':row['request_id']})=='55000'
        assert reject(c,"INSERT INTO analysis_requests(request_id,caller_mode,url_fingerprints) VALUES (:r,'kltn_workbench','[\"https://example.invalid/private\"]'::jsonb)",{'r':'test_'+uuid4().hex})=='23514'


def test_p1_rejects_score_or_source_mismatch(database_bundle):
    with database_bundle['migration'].begin() as c:
        row=request_fixture(c,make_session=False)
        c.execute(text('DELETE FROM p1_assessments WHERE p1_id=:p'),{'p':row['p1_id']})
        sql="""INSERT INTO p1_assessments(p1_id,request_id,prediction_id,decision_status,decision_reason,calibrated_risk_score,
          policy_version,model_version,calibration_version,rulebase_version,preprocessor_version,extractor_version,provenance_snapshot,evidence_spans)
          VALUES (:id,:r,:pred,'WARNING','SYNTHETIC',:score,'eng01-policy-1.0','fixture-model','fixture-cal','fixture-rules','fixture-pre','fixture-extractor',CAST(:snap AS JSONB),CAST(:e AS JSONB))"""
        params={'id':str(uuid4()),'r':row['request_id'],'pred':row['prediction_id'],'score':.9,
                'snap':json.dumps({'schema_version':1,'source_ids':[row['source_id']]}),'e':'[]'}
        assert reject(c,sql,params)=='23514'
        params['score']=.5;params['snap']=json.dumps({'schema_version':1,'source_ids':['unknown_source']})
        assert reject(c,sql,params)=='23514'
        params['snap']=json.dumps({'schema_version':1,'source_ids':[row['source_id']]})
        params['e']=json.dumps([{'span_id':'EV_01','source_id':row['source_id'],'rule_id':'FIN_R02','severity':'HIGH','start_idx':0,'end_idx':5,'offset_unit':'unicode_code_point','matched_text':'must-not-persist'}])
        assert reject(c,sql,params)=='23514'


def test_runtime_start_and_answer_idempotence(database_bundle):
    with database_bundle['migration'].begin() as c:row=request_fixture(c)
    store=VerificationStore(database_bundle['runtime'])
    kwargs=dict(request_id=row['request_id'],p1_id=row['p1_id'],idempotency_key='start',question_codes=row['questions'],ctx_policy_version='fixture-ctx')
    started=store.start(**kwargs)
    assert store.start(**kwargs).replayed
    with pytest.raises(IdempotencyConflict):store.start(**{**kwargs,'question_codes':row['questions'][:1]})
    answer=dict(session_id=started.session_id,expected_revision=1,question_code=row['questions'][0],source_id=row['source_id'],answer_code='YES',observation_id='observation_1',idempotency_key='answer_1')
    first=store.answer(**answer);replay=store.answer(**answer)
    assert first.turn_id==replay.turn_id and replay.replayed
    with pytest.raises(IdempotencyConflict):store.answer(**{**answer,'answer_code':'NO'})
    with database_bundle['runtime'].connect() as c:
        state=c.execute(text('SELECT turn_count,revision FROM verification_sessions WHERE session_id=:s'),{'s':started.session_id}).one()
        assert tuple(state)==(1,2)


def test_concurrent_answers_do_not_lose_revision(database_bundle):
    with database_bundle['migration'].begin() as c:row=request_fixture(c)
    store=VerificationStore(database_bundle['runtime'])
    session=store.start(request_id=row['request_id'],p1_id=row['p1_id'],idempotency_key='race_start',question_codes=row['questions'],ctx_policy_version='fixture-ctx')
    def answer(index):
        try:
            return store.answer(session_id=session.session_id,expected_revision=1,question_code=row['questions'][index],source_id=row['source_id'],answer_code='YES',observation_id='race_'+str(index),idempotency_key='race_'+str(index))
        except VerificationConflict:return None
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(answer,[0,1]))
    assert sum(result is not None for result in results)==1
    winner=next(result for result in results if result)
    with database_bundle['runtime'].connect() as c:
        assert tuple(c.execute(text('SELECT turn_count,revision FROM verification_sessions WHERE session_id=:s'),{'s':session.session_id}).one())==(1,2)


def test_three_answers_close_session_and_retry_does_not_reopen(database_bundle):
    with database_bundle['migration'].begin() as c:row=request_fixture(c)
    store=VerificationStore(database_bundle['runtime'])
    session=store.start(request_id=row['request_id'],p1_id=row['p1_id'],idempotency_key='limit_start',question_codes=row['questions'],ctx_policy_version='fixture')
    first=None
    for index,question in enumerate(row['questions']):
        args=dict(session_id=session.session_id,expected_revision=index+1,question_code=question,source_id=row['source_id'],answer_code='UNKNOWN',observation_id='limit_'+str(index),idempotency_key='limit_'+str(index))
        result=store.answer(**args)
        if index==0:first=args
    assert store.answer(**first).replayed
    with pytest.raises(VerificationConflict):store.answer(**{**first,'expected_revision':4,'idempotency_key':'fourth'})
    with database_bundle['runtime'].connect() as c:
        assert tuple(c.execute(text('SELECT turn_count,revision,session_status FROM verification_sessions WHERE session_id=:s'),{'s':session.session_id}).one())==(3,4,'COMPLETED')


def test_unoffered_question_and_expanded_start_payload_are_rejected(database_bundle):
    with database_bundle['migration'].begin() as c:row=request_fixture(c)
    store=VerificationStore(database_bundle['runtime'])
    session=store.start(request_id=row['request_id'],p1_id=row['p1_id'],idempotency_key='one_question',question_codes=row['questions'][:1],ctx_policy_version='fixture')
    with pytest.raises(VerificationConflict):
        store.answer(session_id=session.session_id,expected_revision=1,question_code=row['questions'][1],source_id=row['source_id'],answer_code='YES',observation_id='not_offered',idempotency_key='not_offered')
    with database_bundle['runtime'].connect() as c:
        assert c.execute(text('SELECT turn_count FROM verification_sessions WHERE session_id=:s'),{'s':session.session_id}).scalar_one()==0


def test_concurrent_start_is_a_single_session(database_bundle):
    with database_bundle['migration'].begin() as c:row=request_fixture(c)
    store=VerificationStore(database_bundle['runtime'])
    def start(_):
        return store.start(request_id=row['request_id'],p1_id=row['p1_id'],idempotency_key='parallel_start',question_codes=row['questions'],ctx_policy_version='fixture')
    with ThreadPoolExecutor(max_workers=2) as pool:receipts=list(pool.map(start,[0,1]))
    assert receipts[0].session_id==receipts[1].session_id
    assert sum(not result.replayed for result in receipts)==1


def test_ttl_hides_then_purges_raw_content(database_bundle):
    with database_bundle['migration'].begin() as c:
        row=request_fixture(c,make_session=False,ttl_seconds=2)
        c.execute(text("INSERT INTO extracted_features(feature_id,request_id,features_json,extractor_version) VALUES (:f,:r,'{\"temporary\":\"synthetic raw payload\"}'::jsonb,'fixture')"),{'f':str(uuid4()),'r':row['request_id']})
    with database_bundle['runtime'].connect() as c:
        assert c.execute(text('SELECT count(*) FROM analysis_sources WHERE source_id=:s'),{'s':row['source_id']}).scalar_one()==1
    time.sleep(2.1)
    with database_bundle['runtime'].connect() as c:
        assert c.execute(text('SELECT count(*) FROM analysis_sources WHERE source_id=:s'),{'s':row['source_id']}).scalar_one()==0
        assert c.execute(text('SELECT count(*) FROM extracted_features WHERE request_id=:r'),{'r':row['request_id']}).scalar_one()==0
    result=sweep(database_bundle['maintenance'])
    assert result['sources_purged']>=1 and result['features_deleted']>=1
    with database_bundle['migration'].connect() as c:
        assert c.execute(text('SELECT content FROM analysis_sources WHERE source_id=:s'),{'s':row['source_id']}).scalar_one() is None
        assert c.execute(text('SELECT calibrated_risk_score FROM p1_assessments WHERE p1_id=:p'),{'p':row['p1_id']}).scalar_one()==.5


def test_publish_rollback_and_frozen_content(database_bundle):
    with database_bundle['migration'].begin() as c:
        first,questions=release_fixture(c)
        first_hash=c.execute(text('SELECT manifest_sha256 FROM knowledge_releases WHERE kb_version=:v'),{'v':first}).scalar_one()
        second,_=release_fixture(c)
        assert reject(c,"UPDATE question_bank SET question_vi='tampered' WHERE q_id=:q",{'q':questions[0]})=='55000'
    with database_bundle['review'].begin() as c:
        c.execute(text("SELECT eng01_rollback_knowledge(:v,'fixture-reviewer',:h)"),{'v':first,'h':first_hash})
        assert c.execute(text('SELECT kb_version FROM knowledge_active_release WHERE singleton')).scalar_one()==first
    with database_bundle['migration'].begin() as c:
        assert c.execute(text('SELECT action FROM knowledge_release_events ORDER BY event_id DESC LIMIT 1')).scalar_one()=='ROLLBACK'
        assert reject(c,'DELETE FROM knowledge_release_events')=='55000'


def test_independent_review_and_manifest_are_required(database_bundle):
    version='review_'+uuid4().hex
    with database_bundle['migration'].begin() as c:
        c.execute(text("INSERT INTO knowledge_releases(kb_version,prepared_by) VALUES (:v,'fixture-author')"),{'v':version})
    with database_bundle['review'].begin() as c:
        digest=c.execute(text('SELECT eng01_release_digest(:v)'),{'v':version}).scalar_one()
        sql='SELECT eng01_publish_knowledge(:v,:reviewer,:h)'
        assert reject(c,sql,{'v':version,'reviewer':'fixture-author','h':digest})=='23514'
        assert reject(c,sql,{'v':version,'reviewer':'fixture-independent','h':'0'*64})=='23514'
        assert reject(c,"SELECT eng01_rollback_knowledge(:v,'fixture-independent',:h)",{'v':version,'h':digest})=='23514'
        c.execute(text(sql),{'v':version,'reviewer':'fixture-independent','h':digest})


def test_parallel_release_audit_keeps_the_actual_previous_version(database_bundle):
    releases=[]
    with database_bundle['migration'].begin() as c:
        for _ in range(2):
            version='parallel_'+uuid4().hex
            c.execute(text("INSERT INTO knowledge_releases(kb_version,prepared_by) VALUES (:v,'fixture-author')"),{'v':version})
            digest=c.execute(text('SELECT eng01_release_digest(:v)'),{'v':version}).scalar_one()
            releases.append((version,digest))
    def publish(item):
        with database_bundle['review'].begin() as c:
            return c.execute(text("SELECT eng01_publish_knowledge(:v,'fixture-independent',:h)"),{'v':item[0],'h':item[1]}).scalar_one()
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(publish,releases))
    with database_bundle['migration'].connect() as c:
        events=c.execute(text('SELECT previous_version,target_version FROM knowledge_release_events WHERE target_version IN (:a,:b) ORDER BY event_id'),{'a':releases[0][0],'b':releases[1][0]}).all()
        assert len(events)==2 and events[1].previous_version==events[0].target_version
        assert c.execute(text('SELECT kb_version FROM knowledge_active_release WHERE singleton')).scalar_one()==events[1].target_version


def test_p2_context_version_and_advice_are_metadata_only(database_bundle):
    with database_bundle['migration'].begin() as c:
        row=request_fixture(c)
        sql="""INSERT INTO p2_shadow_assessments(p2_id,session_id,p1_score_ref,p2_shadow_score,ctx_policy_version,advice_vi,advice_codes)
         VALUES (:id,:s,.5,.7,:ctx,:prose,CAST(:codes AS JSONB))"""
        values={'id':str(uuid4()),'s':row['session_id'],'ctx':'wrong-version','prose':None,'codes':'[]'}
        assert reject(c,sql,values)=='23514'
        values.update(ctx='fixture-ctx',prose='Do not persist free-form input')
        assert reject(c,sql,values)=='23514'
        values.update(prose=None,codes='["VERIFY_SENDER"]')
        c.execute(text(sql),values)


def test_candidate_cannot_be_self_published_by_runtime(database_bundle):
    candidate=str(uuid4())
    with database_bundle['runtime'].begin() as c:
        c.execute(text("""INSERT INTO kb_candidates(cand_id,sanitized_pattern,proposed_payload,prepared_by,sanitization_version)
          VALUES (:id,'synthetic-pattern','{}'::jsonb,'fixture-author','fixture-sanitization')"""),{'id':candidate})
        assert c.execute(text('SELECT status FROM kb_candidates WHERE cand_id=:id'),{'id':candidate}).scalar_one()=='PENDING_REVIEW'
        assert reject(c,"UPDATE kb_candidates SET status='APPROVED',reviewed_by='fixture-author',reviewed_at=now() WHERE cand_id=:id",{'id':candidate})=='42501'
    with database_bundle['review'].begin() as c:
        assert reject(c,"UPDATE kb_candidates SET status='REJECTED',reviewed_by='fixture-author',reviewed_at=now() WHERE cand_id=:id",{'id':candidate})=='23514'
        c.execute(text("UPDATE kb_candidates SET status='REJECTED',reviewed_by='fixture-independent',reviewed_at=now() WHERE cand_id=:id"),{'id':candidate})
