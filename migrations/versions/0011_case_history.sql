CREATE FUNCTION eng01_case_history(
    credential TEXT, requested TEXT, cursor_id TEXT, feedback_cursor UUID
) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog, public, pg_temp AS $$
DECLARE
    actor UUID;
    cursor_time TIMESTAMPTZ;
    result JSONB;
BEGIN
    SELECT principal_id INTO actor FROM public.case_principals WHERE credential_sha256=credential
      AND role='OWNER' AND NOT revoked AND expires_at>clock_timestamp() FOR SHARE;
    IF NOT FOUND THEN RETURN '{"error":"UNAUTHENTICATED"}'::jsonb; END IF;
    IF requested IS NOT NULL THEN
        PERFORM 1 FROM public.case_owners o JOIN public.analysis_requests r USING(request_id)
          WHERE o.principal_id=actor AND o.request_id=requested
          AND r.expires_at>clock_timestamp() AND r.caller_mode='kltn_workbench' FOR SHARE OF o,r;
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        IF feedback_cursor IS NOT NULL THEN
            SELECT created_at INTO cursor_time FROM public.case_feedback
              WHERE request_id=requested AND owner_id=actor AND feedback_id=feedback_cursor;
            IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        END IF;
        SELECT coalesce(jsonb_agg(public.eng01_feedback_receipt(f) ORDER BY f.created_at DESC,f.feedback_id DESC),
                        '[]'::jsonb) INTO result
        FROM (SELECT * FROM public.case_feedback WHERE request_id=requested AND owner_id=actor
              AND (feedback_cursor IS NULL OR (created_at,feedback_id)<(cursor_time,feedback_cursor))
              ORDER BY created_at DESC,feedback_id DESC LIMIT 21) f;
        RETURN jsonb_build_object('items',CASE WHEN jsonb_array_length(result)>20 THEN result-20 ELSE result END,
            'next_cursor',CASE WHEN jsonb_array_length(result)>20 THEN result->19->>'feedback_id' ELSE NULL END);
    END IF;
    IF cursor_id IS NOT NULL THEN
        SELECT r.created_at INTO cursor_time FROM public.case_owners o JOIN public.analysis_requests r USING(request_id)
          WHERE o.request_id=cursor_id AND o.principal_id=actor;
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    END IF;
    SELECT coalesce(jsonb_agg(x.payload ORDER BY x.created_at DESC,x.request_id DESC),'[]'::jsonb) INTO result
    FROM (
        SELECT r.created_at,r.request_id,jsonb_build_object(
            'request_id',r.request_id,'label',o.label,'metadata_revision',o.metadata_revision,
            'created_at',r.created_at,'expires_at',r.expires_at,
            'expired',r.expires_at IS NULL OR r.expires_at<=clock_timestamp(),
            'input_revision',coalesce(c.input_revision,1),
            'p1',CASE WHEN r.expires_at>clock_timestamp() AND p.p1_id IS NOT NULL
                THEN jsonb_build_object('decision_status',p.decision_status,
                'calibrated_risk_score',p.calibrated_risk_score,'policy_version',p.policy_version) ELSE NULL END
        ) AS payload
        FROM public.case_owners o JOIN public.analysis_requests r USING(request_id)
        LEFT JOIN public.p1_assessments p USING(request_id)
        LEFT JOIN public.agent_verification_cases c USING(request_id)
        WHERE o.principal_id=actor AND r.caller_mode='kltn_workbench'
          AND (cursor_id IS NULL OR (r.created_at,r.request_id)<(cursor_time,cursor_id))
        ORDER BY r.created_at DESC,r.request_id DESC LIMIT 21
    ) x;
    RETURN jsonb_build_object('items',CASE WHEN jsonb_array_length(result)>20 THEN result-20 ELSE result END,
        'next_cursor',CASE WHEN jsonb_array_length(result)>20 THEN result->19->>'request_id' ELSE NULL END);
END $$;
REVOKE ALL ON FUNCTION eng01_case_history(TEXT,TEXT,TEXT,UUID) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_case_history(TEXT,TEXT,TEXT,UUID) TO eng01_app;
