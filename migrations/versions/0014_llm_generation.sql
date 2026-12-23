-- B07 read-only generation attempts. Production budgets start disabled.
CREATE TABLE llm_generation_budget(
 budget_id TEXT PRIMARY KEY, active BOOLEAN NOT NULL DEFAULT FALSE,
 max_attempts INTEGER NOT NULL CHECK(max_attempts BETWEEN 1 AND 1000),
 reserved_attempts INTEGER NOT NULL DEFAULT 0 CHECK(reserved_attempts>=0 AND reserved_attempts<=max_attempts),
 max_microusd BIGINT NOT NULL CHECK(max_microusd BETWEEN 1 AND 10000000),
 reserved_microusd BIGINT NOT NULL DEFAULT 0 CHECK(reserved_microusd>=0 AND reserved_microusd<=max_microusd)
);
INSERT INTO llm_generation_budget(budget_id,max_attempts,max_microusd) VALUES('b07-approved-20261221',1000,10000000);
CREATE TABLE llm_generation_attempts(
 attempt_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 principal_id UUID NOT NULL,
 request_id TEXT NOT NULL,
 origin_turn_id TEXT NOT NULL CHECK(length(origin_turn_id) BETWEEN 1 AND 160),
 scope JSONB NOT NULL CHECK(octet_length(scope::text)<=131072),
 prompt_sha256 TEXT NOT NULL CHECK(prompt_sha256 ~ '^[a-f0-9]{64}$'),
 provider TEXT NOT NULL CHECK(provider IN ('GEMINI','OPENAI')),
 model TEXT NOT NULL,
 budget_id TEXT NOT NULL REFERENCES llm_generation_budget,
 reserve_microusd INTEGER NOT NULL CHECK(reserve_microusd IN (3300,7200)),
 dispatch_token UUID NOT NULL DEFAULT gen_random_uuid(),
 deadline_at TIMESTAMPTZ NOT NULL,
 count_started BOOLEAN NOT NULL DEFAULT FALSE,
 status TEXT NOT NULL DEFAULT 'RESERVED' CHECK(status IN ('RESERVED','SENT','SUCCEEDED','FAILED','SENT_UNCONFIRMED')),
 result JSONB, usage JSONB,
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 FOREIGN KEY(request_id,principal_id) REFERENCES case_owners(request_id,principal_id) ON DELETE CASCADE,
 UNIQUE(principal_id,request_id,origin_turn_id)
);
CREATE INDEX llm_generation_request_idx ON llm_generation_attempts(request_id);
CREATE INDEX llm_generation_budget_idx ON llm_generation_attempts(budget_id);
REVOKE ALL ON llm_generation_budget,llm_generation_attempts FROM PUBLIC,eng01_app,eng01_maintenance,eng01_reviewer;

CREATE FUNCTION eng01_llm_scope(p_credential TEXT,p_request TEXT,p_scope JSONB) RETURNS BOOLEAN
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID; snap JSONB; target JSONB; evaluation JSONB;
BEGIN
 -- Same lock order as CORE commit. Hold only during this short DB transaction.
 PERFORM pg_advisory_xact_lock(hashtextextended('agent:'||p_request,0));
 actor:=public.eng01_core_owner(p_credential,p_request);
 PERFORM 1 FROM public.case_principals WHERE principal_id=actor FOR SHARE;
 PERFORM 1 FROM public.case_owners WHERE request_id=p_request AND principal_id=actor FOR SHARE;
 PERFORM 1 FROM public.analysis_requests WHERE request_id=p_request FOR SHARE;
 PERFORM 1 FROM public.analysis_sources WHERE request_id=p_request FOR SHARE;
 IF public.eng01_core_owner(p_credential,p_request) IS DISTINCT FROM actor THEN RETURN FALSE; END IF;
 IF jsonb_typeof(p_scope) IS DISTINCT FROM 'object'
    OR NOT (p_scope ?& ARRAY['owner_id','case_id','origin_turn_id','target_id','revision','snapshot_hash','fact_ids','rule_ids','valid_until','authorized','synthetic','data_right'])
    OR jsonb_typeof(p_scope->'fact_ids') IS DISTINCT FROM 'array'
    OR jsonb_typeof(p_scope->'rule_ids') IS DISTINCT FROM 'array'
    THEN RETURN FALSE; END IF;
 IF actor IS NULL OR actor::text IS DISTINCT FROM p_scope->>'owner_id'
    OR p_scope->>'authorized' IS DISTINCT FROM 'true' OR p_scope->>'synthetic' IS DISTINCT FROM 'true'
    OR p_scope->>'data_right' IS DISTINCT FROM 'LLM_OUTBOUND_ALLOWED'
    OR (p_scope->>'valid_until')::timestamptz<=clock_timestamp() THEN RETURN FALSE; END IF;
 SELECT snapshot INTO snap FROM public.core_sessions WHERE request_id=p_request AND principal_id=actor FOR SHARE;
 IF snap IS NULL OR snap->'state'->>'case_id' IS DISTINCT FROM p_scope->>'case_id'
    OR snap->'state'->>'revision' IS DISTINCT FROM p_scope->>'revision'
    OR snap->'state'->'last_result'->>'snapshot_hash' IS DISTINCT FROM p_scope->>'snapshot_hash'
    THEN RETURN FALSE; END IF;
 SELECT t INTO target FROM jsonb_array_elements(snap->'state'->'last_result'->'targets') t
    WHERE t->>'target_id'=p_scope->>'target_id';
 SELECT t INTO evaluation FROM jsonb_array_elements(snap->'state'->'evaluation'->'targets') t
    WHERE t->>'target_id'=p_scope->>'target_id';
 IF target IS NULL OR evaluation IS NULL OR target->>'processing_status'<>'COMPLETED'
    OR target->>'risk_maturity'<>'FINAL' THEN RETURN FALSE; END IF;
 IF jsonb_array_length(p_scope->'fact_ids') NOT BETWEEN 1 AND 32
    OR jsonb_array_length(p_scope->'rule_ids') NOT BETWEEN 1 AND 38 OR EXISTS(
    SELECT 1 FROM jsonb_array_elements_text(p_scope->'fact_ids') f
    WHERE NOT EXISTS(SELECT 1 FROM jsonb_array_elements(evaluation->'evidence') e WHERE e->>'evidence_id'=f))
    OR EXISTS(SELECT 1 FROM jsonb_array_elements_text(p_scope->'rule_ids') r
       WHERE NOT (evaluation->'matched_rules' ? r)) THEN RETURN FALSE; END IF;
 RETURN TRUE;
END $$;

CREATE FUNCTION eng01_llm_reserve(p_credential TEXT,p_request TEXT,p_scope JSONB,p_hash TEXT,
 p_provider TEXT,p_model TEXT,p_reserve INTEGER,p_deadline TIMESTAMPTZ) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID; budget public.llm_generation_budget%ROWTYPE; item public.llm_generation_attempts%ROWTYPE;
BEGIN
 IF NOT public.eng01_llm_scope(p_credential,p_request,p_scope) THEN RETURN '{"error":"DENIED"}'; END IF;
 IF p_deadline IS NULL OR p_deadline<=clock_timestamp() OR p_deadline>clock_timestamp()+interval '3 seconds' THEN RETURN '{"error":"DEADLINE"}'; END IF;
 actor:=public.eng01_core_owner(p_credential,p_request);
 IF NOT ((p_provider='GEMINI' AND p_model='gemini-3.5-flash-lite' AND p_reserve=3300)
    OR (p_provider='OPENAI' AND p_model='gpt-5.4-mini-2026-03-17' AND p_reserve=7200))
    THEN RETURN '{"error":"CONFIG"}'; END IF;
 SELECT * INTO budget FROM public.llm_generation_budget WHERE budget_id='b07-approved-20261221' FOR UPDATE;
 IF NOT budget.active THEN RETURN '{"error":"BUDGET_DISABLED"}'; END IF;
 SELECT * INTO item FROM public.llm_generation_attempts
    WHERE principal_id=actor AND request_id=p_request AND origin_turn_id=p_scope->>'origin_turn_id';
 IF FOUND THEN
    IF item.scope<>p_scope OR item.prompt_sha256<>p_hash OR item.provider<>p_provider OR item.model<>p_model
       THEN RETURN '{"error":"CONFLICT"}'; END IF;
    IF item.deadline_at<=clock_timestamp() AND item.status IN ('RESERVED','SENT') THEN
       UPDATE public.llm_generation_attempts SET status=CASE WHEN status='SENT' THEN 'SENT_UNCONFIRMED' ELSE 'FAILED' END WHERE attempt_id=item.attempt_id RETURNING * INTO item;
    END IF;
    RETURN jsonb_build_object('attempt_id',item.attempt_id,'status',item.status,'replay',true,'result',item.result);
 END IF;
 IF budget.reserved_attempts>=budget.max_attempts OR budget.reserved_microusd+p_reserve>budget.max_microusd
    THEN RETURN '{"error":"BUDGET_EXHAUSTED"}'; END IF;
 INSERT INTO public.llm_generation_attempts(principal_id,request_id,origin_turn_id,scope,prompt_sha256,provider,model,budget_id,reserve_microusd,deadline_at)
 VALUES(actor,p_request,p_scope->>'origin_turn_id',p_scope,p_hash,p_provider,p_model,budget.budget_id,p_reserve,p_deadline)
 RETURNING * INTO item;
 UPDATE public.llm_generation_budget SET reserved_attempts=reserved_attempts+1,reserved_microusd=reserved_microusd+p_reserve WHERE budget_id=budget.budget_id;
 RETURN jsonb_build_object('attempt_id',item.attempt_id,'dispatch_token',item.dispatch_token,'status',item.status,'replay',false);
END $$;

CREATE FUNCTION eng01_llm_transition(p_credential TEXT,p_request TEXT,p_attempt UUID,p_token UUID,
 p_action TEXT,p_result JSONB,p_usage JSONB) RETURNS BOOLEAN
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID; item public.llm_generation_attempts%ROWTYPE;
BEGIN
 -- Acquire before the attempt row, matching reserve/scope and avoiding lock inversion.
 PERFORM pg_advisory_xact_lock(hashtextextended('agent:'||p_request,0));
 actor:=public.eng01_core_owner(p_credential,p_request);
 IF actor IS NULL THEN RETURN FALSE; END IF;
 SELECT * INTO item FROM public.llm_generation_attempts
 WHERE attempt_id=p_attempt AND request_id=p_request AND principal_id=actor AND dispatch_token=p_token FOR UPDATE;
 IF NOT FOUND THEN RETURN FALSE; END IF;
 IF p_action IN ('COUNT','SENT','SUCCEEDED') AND NOT public.eng01_llm_scope(p_credential,p_request,item.scope)
    THEN RETURN FALSE; END IF;
 IF p_action IN ('COUNT','SENT','SUCCEEDED') AND clock_timestamp()>=item.deadline_at THEN RETURN FALSE; END IF;
 IF p_action='COUNT' AND item.status='RESERVED' AND NOT item.count_started THEN
    UPDATE public.llm_generation_attempts SET count_started=true,updated_at=clock_timestamp() WHERE attempt_id=p_attempt;
 ELSIF p_action='SENT' AND item.status='RESERVED' AND item.count_started THEN
    UPDATE public.llm_generation_attempts SET status='SENT',updated_at=clock_timestamp() WHERE attempt_id=p_attempt;
 ELSIF p_action IN ('SUCCEEDED','FAILED','SENT_UNCONFIRMED')
    AND item.status IN ('RESERVED','SENT')
    AND (p_action<>'SUCCEEDED' OR item.status='SENT')
    AND (p_action<>'SENT_UNCONFIRMED' OR item.status='SENT') THEN
    IF p_result IS NULL OR octet_length(p_result::text)>32768 OR octet_length(coalesce(p_usage,'{}')::text)>8192 THEN RETURN FALSE; END IF;
    UPDATE public.llm_generation_attempts SET status=p_action,result=p_result,usage=p_usage,updated_at=clock_timestamp() WHERE attempt_id=p_attempt;
 ELSE RETURN FALSE;
 END IF;
 RETURN TRUE;
END $$;
REVOKE ALL ON FUNCTION eng01_llm_scope(TEXT,TEXT,JSONB),eng01_llm_reserve(TEXT,TEXT,JSONB,TEXT,TEXT,TEXT,INTEGER,TIMESTAMPTZ),
 eng01_llm_transition(TEXT,TEXT,UUID,UUID,TEXT,JSONB,JSONB) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_llm_scope(TEXT,TEXT,JSONB),eng01_llm_reserve(TEXT,TEXT,JSONB,TEXT,TEXT,TEXT,INTEGER,TIMESTAMPTZ),
 eng01_llm_transition(TEXT,TEXT,UUID,UUID,TEXT,JSONB,JSONB) TO eng01_app;
