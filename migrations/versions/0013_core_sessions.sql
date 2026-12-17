CREATE TABLE core_sessions (
    request_id TEXT PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,
    principal_id UUID NOT NULL,
    state_version INTEGER NOT NULL CHECK (state_version > 0),
    source_ids JSONB NOT NULL CHECK (jsonb_typeof(source_ids)='array' AND jsonb_array_length(source_ids)>0),
    snapshot JSONB NOT NULL CHECK (snapshot->>'schema' = '1' AND octet_length(snapshot::text) <= 2500000),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    FOREIGN KEY (request_id,principal_id) REFERENCES case_owners(request_id,principal_id) ON DELETE CASCADE
);
CREATE INDEX core_sessions_principal_idx ON core_sessions(principal_id);
CREATE TABLE core_commands (
    request_id TEXT NOT NULL REFERENCES core_sessions ON DELETE CASCADE,
    key_sha256 TEXT NOT NULL CHECK (key_sha256 ~ '^[a-f0-9]{64}$'),
    payload_sha256 TEXT NOT NULL CHECK (payload_sha256 ~ '^[a-f0-9]{64}$'),
    state_version INTEGER NOT NULL CHECK(state_version > 0),
    receipt JSONB NOT NULL CHECK (receipt->>'schema_version'='core-session.1' AND receipt->>'test_only'='true'),
    PRIMARY KEY (request_id,key_sha256),
    UNIQUE (request_id,state_version)
);
REVOKE ALL ON core_sessions,core_commands FROM PUBLIC,eng01_app,eng01_maintenance,eng01_reviewer;

CREATE FUNCTION eng01_core_owner(p_credential TEXT,p_request TEXT) RETURNS UUID
LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
    SELECT o.principal_id FROM public.case_owners o
    JOIN public.case_principals p USING(principal_id)
    JOIN public.analysis_requests r USING(request_id)
    WHERE o.request_id=p_request AND p.credential_sha256=p_credential
      AND p.role='OWNER' AND NOT p.revoked AND p.expires_at>clock_timestamp()
      AND r.caller_mode='kltn_workbench' AND r.expires_at>clock_timestamp()
      AND EXISTS(SELECT 1 FROM public.analysis_sources s WHERE s.request_id=p_request)
      AND NOT EXISTS(SELECT 1 FROM public.core_sessions cs WHERE cs.request_id=p_request
          AND cs.source_ids IS DISTINCT FROM (SELECT jsonb_agg(src.source_id ORDER BY src.source_id)
                                               FROM public.analysis_sources src WHERE src.request_id=p_request))
      AND NOT EXISTS(SELECT 1 FROM public.analysis_sources s WHERE s.request_id=p_request
                     AND (s.expires_at<=clock_timestamp() OR s.purged_at IS NOT NULL OR s.content IS NULL))
$$;

CREATE FUNCTION eng01_core_read(p_credential TEXT,p_request TEXT,p_key TEXT) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID; state public.core_sessions%ROWTYPE; replay JSONB; answer JSONB;
BEGIN
    actor:=public.eng01_core_owner(p_credential,p_request);
    IF actor IS NULL THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    SELECT * INTO state FROM public.core_sessions WHERE request_id=p_request AND principal_id=actor;
    SELECT jsonb_build_object('payload_hash',payload_sha256,'receipt',receipt) INTO replay
      FROM public.core_commands WHERE request_id=p_request AND key_sha256=p_key;
    answer:=jsonb_build_object('owner_id',actor,'state_version',coalesce(state.state_version,0),
                              'snapshot',state.snapshot,'replay',replay);
    IF public.eng01_core_owner(p_credential,p_request) IS DISTINCT FROM actor THEN
        RETURN '{"error":"NOT_FOUND"}'::jsonb;
    END IF;
    RETURN answer;
END $$;

CREATE FUNCTION eng01_core_commit(p_credential TEXT,p_request TEXT,p_key TEXT,p_hash TEXT,
    p_expected INTEGER,p_snapshot JSONB,p_receipt JSONB) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID; previous public.core_sessions%ROWTYPE; replay public.core_commands%ROWTYPE;
BEGIN
    actor:=public.eng01_core_owner(p_credential,p_request);
    IF actor IS NULL THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    PERFORM pg_advisory_xact_lock(hashtextextended('agent:'||p_request,0));
    -- Recheck after waiting; coordinate with existing owner/delete paths.
    actor:=public.eng01_core_owner(p_credential,p_request);
    IF actor IS NULL THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    PERFORM 1 FROM public.case_principals WHERE principal_id=actor FOR SHARE;
    PERFORM 1 FROM public.case_owners WHERE request_id=p_request AND principal_id=actor FOR SHARE;
    PERFORM 1 FROM public.analysis_requests WHERE request_id=p_request FOR SHARE;
    PERFORM 1 FROM public.analysis_sources WHERE request_id=p_request FOR SHARE;
    IF public.eng01_core_owner(p_credential,p_request) IS DISTINCT FROM actor THEN
        RETURN '{"error":"NOT_FOUND"}'::jsonb;
    END IF;
    SELECT * INTO replay FROM public.core_commands WHERE request_id=p_request AND key_sha256=p_key;
    IF FOUND THEN
        IF replay.payload_sha256<>p_hash THEN RETURN '{"error":"CONFLICT"}'::jsonb; END IF;
        RETURN replay.receipt;
    END IF;
    SELECT * INTO previous FROM public.core_sessions WHERE request_id=p_request FOR UPDATE;
    IF coalesce(previous.state_version,0) IS DISTINCT FROM p_expected
       OR (previous.request_id IS NOT NULL AND previous.principal_id<>actor) THEN
        RETURN '{"error":"CONFLICT"}'::jsonb;
    END IF;
    IF p_expected IS NULL OR p_expected<0 OR p_key !~ '^[a-f0-9]{64}$' OR p_hash !~ '^[a-f0-9]{64}$'
       OR p_snapshot->'state'->>'owner_id' IS DISTINCT FROM actor::text
       OR (p_receipt->>'state_version')::integer IS DISTINCT FROM p_expected+1
       OR p_receipt->'result'->>'case_id' IS DISTINCT FROM p_snapshot->'state'->>'case_id'
       OR (previous.request_id IS NOT NULL
           AND previous.snapshot->'state'->>'case_id' IS DISTINCT FROM p_snapshot->'state'->>'case_id')
    THEN RAISE EXCEPTION 'Invalid CORE checkpoint' USING ERRCODE='23514'; END IF;
    INSERT INTO public.core_sessions(request_id,principal_id,state_version,source_ids,snapshot)
      VALUES(p_request,actor,p_expected+1,
             (SELECT jsonb_agg(src.source_id ORDER BY src.source_id) FROM public.analysis_sources src WHERE src.request_id=p_request),
             p_snapshot)
      ON CONFLICT(request_id) DO UPDATE SET state_version=EXCLUDED.state_version,
        snapshot=EXCLUDED.snapshot,updated_at=clock_timestamp();
    INSERT INTO public.core_commands(request_id,key_sha256,payload_sha256,state_version,receipt)
      VALUES(p_request,p_key,p_hash,p_expected+1,p_receipt);
    -- Time can advance during writes/triggers. Exception rolls back ALL writes.
    IF public.eng01_core_owner(p_credential,p_request) IS DISTINCT FROM actor THEN
        RAISE EXCEPTION 'CORE resource expired' USING ERRCODE='P0002';
    END IF;
    RETURN p_receipt;
END $$;

CREATE FUNCTION eng01_core_purge_expired(p_batch INTEGER) RETURNS INTEGER
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE removed INTEGER;
BEGIN
    IF p_batch IS NULL OR p_batch NOT BETWEEN 1 AND 1000 THEN
        RAISE EXCEPTION 'Invalid purge batch' USING ERRCODE='23514';
    END IF;
    WITH due AS (
        SELECT s.request_id FROM public.core_sessions s
        JOIN public.analysis_requests r USING(request_id)
        JOIN public.case_principals p ON p.principal_id=s.principal_id
        WHERE r.expires_at<=clock_timestamp() OR p.expires_at<=clock_timestamp() OR p.revoked
          OR EXISTS(SELECT 1 FROM public.analysis_sources src WHERE src.request_id=s.request_id
                    AND (src.expires_at<=clock_timestamp() OR src.purged_at IS NOT NULL))
        ORDER BY s.updated_at LIMIT p_batch FOR UPDATE OF s SKIP LOCKED
    )
    DELETE FROM public.core_sessions s USING due WHERE s.request_id=due.request_id;
    GET DIAGNOSTICS removed=ROW_COUNT;
    RETURN removed;
END $$;

REVOKE ALL ON FUNCTION eng01_core_owner(TEXT,TEXT),eng01_core_read(TEXT,TEXT,TEXT),
 eng01_core_commit(TEXT,TEXT,TEXT,TEXT,INTEGER,JSONB,JSONB),eng01_core_purge_expired(INTEGER) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_core_read(TEXT,TEXT,TEXT),
 eng01_core_commit(TEXT,TEXT,TEXT,TEXT,INTEGER,JSONB,JSONB) TO eng01_app;
GRANT EXECUTE ON FUNCTION eng01_core_purge_expired(INTEGER) TO eng01_maintenance;
