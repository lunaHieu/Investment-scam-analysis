-- Read-only replay: never grant a dispatch lease or reserve another budget.
CREATE FUNCTION eng01_llm_lookup(p_credential TEXT,p_request TEXT,p_scope JSONB,
 p_hash TEXT,p_provider TEXT,p_model TEXT) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID; item public.llm_generation_attempts%ROWTYPE; visible_status TEXT;
BEGIN
 IF NOT public.eng01_llm_scope(p_credential,p_request,p_scope) THEN RETURN '{"error":"DENIED"}'; END IF;
 actor:=public.eng01_core_owner(p_credential,p_request);
 IF actor IS NULL THEN RETURN '{"error":"DENIED"}'; END IF;
 SELECT * INTO item FROM public.llm_generation_attempts
 WHERE principal_id=actor AND request_id=p_request AND origin_turn_id=p_scope->>'origin_turn_id';
 IF NOT FOUND THEN RETURN '{"error":"MISSING"}'; END IF;
 IF item.scope<>p_scope OR item.prompt_sha256<>p_hash OR item.provider<>p_provider OR item.model<>p_model
 THEN RETURN '{"error":"CONFLICT"}'; END IF;
 visible_status:=item.status;
 IF item.deadline_at<=clock_timestamp() THEN
   IF item.status='SENT' THEN visible_status:='SENT_UNCONFIRMED';
   ELSIF item.status='RESERVED' THEN visible_status:='FAILED'; END IF;
 END IF;
 RETURN jsonb_build_object('attempt_id',item.attempt_id,'status',visible_status,'replay',true,'result',item.result);
END $$;
REVOKE ALL ON FUNCTION eng01_llm_lookup(TEXT,TEXT,JSONB,TEXT,TEXT,TEXT) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_llm_lookup(TEXT,TEXT,JSONB,TEXT,TEXT,TEXT) TO eng01_app;
