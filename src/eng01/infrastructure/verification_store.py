"""Transactional persistence only; no Agent question selection or P2 heuristics."""
import hashlib
import json
import re
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from eng01.application.ports import IdempotencyConflict, VerificationConflict, SessionReceipt, TurnReceipt


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def key_valid(value):
    if not isinstance(value,str) or not 1<=len(value.strip())<=200:
        raise ValueError('An idempotency key of 1..200 characters is required')
    return hashlib.sha256(value.encode()).hexdigest()


class VerificationStore:
    def __init__(self,engine):self.engine=engine

    def start(self,*,request_id,p1_id,idempotency_key,question_codes,ctx_policy_version):
        idempotency_key=key_valid(idempotency_key)
        if not 1<=len(question_codes)<=3 or len(set(question_codes))!=len(question_codes):
            raise ValueError('One to three distinct offered questions required')
        payload=fingerprint({'request_id':request_id,'p1_id':str(p1_id),'questions':list(question_codes),'ctx_policy_version':ctx_policy_version})
        try:
            with self.engine.begin() as c:
                if not c.execute(text('SELECT 1 FROM analysis_requests WHERE request_id=:r AND expires_at>clock_timestamp()'),{'r':request_id}).scalar():
                    raise VerificationConflict('Request unavailable or expired')
                existing=c.execute(text('SELECT * FROM verification_sessions WHERE request_id=:r AND idempotency_key=:k FOR UPDATE'),{'r':request_id,'k':idempotency_key}).mappings().first()
                if existing:
                    if existing['payload_sha256']!=payload:raise IdempotencyConflict('Key reused with a different request')
                    return SessionReceipt(str(existing['session_id']),existing['revision'],existing['kb_version'],True)
                version=c.execute(text('SELECT kb_version FROM knowledge_active_release WHERE singleton')).scalar_one_or_none()
                if not version:raise VerificationConflict('No published question release is active')
                result=c.execute(text('''INSERT INTO verification_sessions(session_id,request_id,p1_id,ctx_policy_version,idempotency_key,payload_sha256,kb_version,question_snapshot)
                    VALUES (:s,:r,:p,:ctx,:k,:h,:v,CAST(:q AS JSONB)) ON CONFLICT(request_id,idempotency_key) DO NOTHING RETURNING session_id'''),
                    {'s':str(uuid4()),'r':request_id,'p':str(p1_id),'ctx':ctx_policy_version,'k':idempotency_key,'h':payload,'v':version,'q':json.dumps(list(question_codes))}).scalar_one_or_none()
                row=c.execute(text('SELECT * FROM verification_sessions WHERE request_id=:r AND idempotency_key=:k FOR UPDATE'),{'r':request_id,'k':idempotency_key}).mappings().one()
                if row['payload_sha256']!=payload:raise IdempotencyConflict('Key reused with a different request')
                return SessionReceipt(str(row['session_id']),row['revision'],row['kb_version'],result is None)
        except IntegrityError:
            raise VerificationConflict('Invalid request ownership, question release or session state') from None

    def answer(self,*,session_id,expected_revision,question_code,source_id,answer_code,observation_id,idempotency_key):
        idempotency_key=key_valid(idempotency_key)
        if not isinstance(observation_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,120}',observation_id):
            raise ValueError('Observation identifier must be an opaque technical ID')
        if type(expected_revision) is not int or expected_revision<1 or answer_code not in {'YES','NO','UNKNOWN','SKIPPED'}:
            raise ValueError('Invalid answer or revision')
        payload=fingerprint({'session':str(session_id),'revision':expected_revision,'question':question_code,
            'source':source_id,'answer':answer_code,'observation':observation_id})
        try:
            with self.engine.begin() as c:
                session=c.execute(text('SELECT s.* FROM verification_sessions s JOIN analysis_requests r USING(request_id) WHERE session_id=:s AND r.expires_at>clock_timestamp() FOR UPDATE OF s'),{'s':str(session_id)}).mappings().first()
                if not session:raise VerificationConflict('Session unavailable or expired')
                replay=c.execute(text('SELECT * FROM verification_turns WHERE session_id=:s AND idempotency_key=:k'),{'s':str(session_id),'k':idempotency_key}).mappings().first()
                if replay:
                    if replay['payload_sha256']!=payload:raise IdempotencyConflict('Key reused with a different answer')
                    return TurnReceipt(str(replay['turn_id']),str(session_id),replay['turn_index'],replay['session_revision'],replay['answer_code'],True)
                if session['revision']!=expected_revision or session['session_status']!='ACTIVE':
                    raise VerificationConflict('Stale revision or closed session')
                if question_code not in session['question_snapshot']:
                    raise VerificationConflict('Question was not offered in this session')
                question=c.execute(text('SELECT * FROM question_bank WHERE q_id=:q AND kb_version=:v'),{'q':question_code,'v':session['kb_version']}).mappings().one()
                fact={'observation_id':observation_id,'source_id':source_id,'question_id':question_code,'answer':answer_code,
                    'provenance':'user_reported','verification_status':'UNVERIFIED','observed_at':datetime.now(timezone.utc).isoformat()}
                row=c.execute(text('''INSERT INTO verification_turns(turn_id,session_id,turn_index,target_ctx_rule,question_code,answer_code,fact_observation,
                    expected_revision,session_revision,idempotency_key,payload_sha256,source_id,question_kb_version,fact_id)
                    VALUES (:t,:s,:i,:ctx,:q,:a,CAST(:fact AS JSONB),:rev,:next,:key,:hash,:source,:kb,:fid) RETURNING *'''),
                    {'t':str(uuid4()),'s':str(session_id),'i':session['turn_count']+1,'ctx':question['ctx_rule_code'],'q':question_code,
                     'a':answer_code,'fact':json.dumps(fact),'rev':expected_revision,'next':expected_revision+1,'key':idempotency_key,
                     'hash':payload,'source':source_id,'kb':session['kb_version'],'fid':question['fact_id']}).mappings().one()
                return TurnReceipt(str(row['turn_id']),str(session_id),row['turn_index'],row['session_revision'],row['answer_code'],False)
        except IntegrityError:
            raise VerificationConflict('Duplicate fact, stale revision or invalid source/question') from None
