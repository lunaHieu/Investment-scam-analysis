CREATE TABLE admin_catalog(
 kind TEXT NOT NULL CHECK(kind IN ('model','evaluation','data','policy','integration')),
 id TEXT NOT NULL CHECK(id ~ '^[A-Za-z0-9_.:-]{1,160}$'),
 document JSONB NOT NULL,digest TEXT NOT NULL CHECK(digest ~ '^[a-f0-9]{64}$'),
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),PRIMARY KEY(kind,id));
CREATE TABLE admin_feedback_quarantine(
 feedback_id UUID PRIMARY KEY REFERENCES case_feedback ON DELETE CASCADE,
 actor UUID NOT NULL REFERENCES case_principals,revision INTEGER NOT NULL,created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp());
CREATE TABLE admin_policy_comparisons(
 actor UUID NOT NULL REFERENCES case_principals,key_hash TEXT NOT NULL,payload_hash TEXT NOT NULL,result JSONB NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),PRIMARY KEY(actor,key_hash));
CREATE TABLE admin_query_snapshots(
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),actor UUID NOT NULL REFERENCES case_principals,
 filters JSONB NOT NULL,rows JSONB NOT NULL,as_of TIMESTAMPTZ NOT NULL,
 expires_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()+interval '10 minutes');
REVOKE ALL ON admin_catalog,admin_feedback_quarantine,admin_policy_comparisons,admin_query_snapshots FROM PUBLIC,eng01_app;
CREATE FUNCTION eng01_admin_workbench(credential TEXT,action TEXT,params JSONB) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE principal public.case_principals%ROWTYPE;sec TEXT:=params->>'section';scope TEXT;
 rows JSONB:='[]';filtered JSONB;result JSONB;grants JSONB;stamp TIMESTAMPTZ;
 n INTEGER;off INTEGER:=coalesce((params->>'offset')::integer,0);
 cache public.admin_query_snapshots%ROWTYPE;sid UUID;first_doc JSONB;second_doc JSONB;k TEXT;h TEXT;prior public.admin_policy_comparisons%ROWTYPE;
BEGIN
 SELECT * INTO principal FROM public.case_principals p WHERE p.credential_sha256=credential AND NOT p.revoked AND p.expires_at>clock_timestamp() FOR SHARE;
 IF NOT FOUND THEN RETURN '{"error":"FORBIDDEN"}';END IF;
 PERFORM 1 FROM public.backend_actor_grants g WHERE g.principal_id=principal.principal_id FOR SHARE;
 SELECT coalesce(jsonb_agg(g.scope ORDER BY g.scope),'[]') INTO grants FROM public.backend_actor_grants g WHERE g.principal_id=principal.principal_id;
 IF principal.role='OPS_ADMIN' THEN
  scope:=CASE WHEN sec IN ('sources','releases') THEN 'KN_REVIEW' ELSE 'OPS_READ' END;
  IF sec IN ('sources','releases') AND NOT(grants ?| ARRAY['KN_PREPARE','KN_REVIEW','RELEASE_ADMIN']) THEN RETURN '{"error":"FORBIDDEN"}';END IF;
  IF sec NOT IN ('session','sources','releases') AND action='READ' AND NOT(grants ? 'OPS_READ') THEN RETURN '{"error":"FORBIDDEN"}';END IF;
 ELSIF principal.role='CASE_REVIEWER' AND sec IN ('session','feedback') AND action='READ' THEN NULL;
 ELSIF principal.role='CASE_REVIEWER' AND action='QUARANTINE' THEN NULL;
 ELSE RETURN '{"error":"FORBIDDEN"}';END IF;
 stamp:=least(coalesce((params->>'as_of')::timestamptz,clock_timestamp()),clock_timestamp());
 IF off<0 OR off>100000 THEN RETURN '{"error":"INVALID"}';END IF;
 DELETE FROM public.admin_query_snapshots WHERE expires_at<=clock_timestamp();
 DELETE FROM public.admin_policy_comparisons WHERE created_at<clock_timestamp()-interval '30 days';
 IF action='READ' AND params->>'snapshot_id' IS NOT NULL THEN
  SELECT * INTO cache FROM public.admin_query_snapshots WHERE id=(params->>'snapshot_id')::uuid AND actor=principal.principal_id AND expires_at>clock_timestamp();
  IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}';END IF;
  IF cache.filters IS DISTINCT FROM params-ARRAY['offset','snapshot_id','as_of'] THEN RETURN '{"error":"CONFLICT"}';END IF;
  n:=jsonb_array_length(cache.rows);
  SELECT coalesce(jsonb_agg(value ORDER BY ord),'[]') INTO rows FROM jsonb_array_elements(cache.rows) WITH ORDINALITY e(value,ord) WHERE ord>off AND ord<=off+50;
  RETURN jsonb_build_object('items',rows,'total',n,'offset',off,'next_offset',CASE WHEN off+50<n THEN off+50 ELSE NULL END,'as_of',cache.as_of,'snapshot_id',cache.id,
   'applied_filters',cache.filters,'summary',jsonb_build_object('sample_count',n,'mean_duration_ms',(SELECT avg((v->>'duration_ms')::numeric) FROM jsonb_array_elements(cache.rows) v WHERE v ? 'duration_ms')));
 END IF;
 IF action='REGISTER' THEN
  IF principal.role<>'OPS_ADMIN' OR NOT(grants ? 'RELEASE_ADMIN') THEN RETURN '{"error":"FORBIDDEN"}';END IF;
  h:=encode(sha256(convert_to(params::text,'UTF8')),'hex');
  INSERT INTO public.admin_catalog(kind,id,document,digest) VALUES(params->>'kind',params->>'id',params,h) ON CONFLICT DO NOTHING;
  SELECT document,digest INTO result,k FROM public.admin_catalog WHERE kind=params->>'kind' AND id=params->>'id';
  IF k<>h THEN RETURN '{"error":"CONFLICT"}';END IF;
  IF NOT EXISTS(SELECT 1 FROM public.backend_release_audit b WHERE b.kind='CATALOG' AND b.subject_id=params->>'id' AND b.digest=k) THEN
   INSERT INTO public.backend_release_audit(kind,subject_id,action,actor,revision,digest,reason_code)
    VALUES('CATALOG',params->>'id','REGISTER',principal.principal_id,1,k,'METADATA_REGISTERED');
  END IF;
  RETURN result||jsonb_build_object('digest',k);
 ELSIF action='COMPARE' THEN
  IF principal.role<>'OPS_ADMIN' OR NOT(grants ? 'RELEASE_ADMIN') THEN RETURN '{"error":"FORBIDDEN"}';END IF;
  SELECT document INTO first_doc FROM public.admin_catalog WHERE kind='policy' AND id=params->>'first';
  SELECT document INTO second_doc FROM public.admin_catalog WHERE kind='policy' AND id=params->>'second';
  IF first_doc IS NULL OR second_doc IS NULL THEN RETURN '{"error":"NOT_FOUND"}';END IF;
  IF NOT(first_doc->>'provenance'='SYNTHETIC' AND second_doc->>'provenance'='SYNTHETIC')
   OR (params->>'score')::float NOT BETWEEN 0 AND 100 THEN RETURN '{"error":"INVALID"}';END IF;
  k:=encode(sha256(convert_to(params->>'idempotency_key','UTF8')),'hex');
  h:=encode(sha256(convert_to(params::text,'UTF8')),'hex');
  SELECT * INTO prior FROM public.admin_policy_comparisons WHERE actor=principal.principal_id AND key_hash=k FOR UPDATE;
  IF FOUND THEN
   IF prior.payload_hash<>h THEN RETURN '{"error":"CONFLICT"}';END IF;RETURN prior.result;
  END IF;
  result:=jsonb_build_object('scope','SIMULATION_ONLY','score',(params->>'score')::numeric,'first',first_doc,'second',second_doc,
   'levels',jsonb_build_array(
    CASE WHEN (params->>'score')::numeric >= (first_doc#>>'{metadata,high}')::numeric THEN 'HIGH' WHEN (params->>'score')::numeric >= (first_doc#>>'{metadata,medium}')::numeric THEN 'MEDIUM' ELSE 'LOW' END,
    CASE WHEN (params->>'score')::numeric >= (second_doc#>>'{metadata,high}')::numeric THEN 'HIGH' WHEN (params->>'score')::numeric >= (second_doc#>>'{metadata,medium}')::numeric THEN 'MEDIUM' ELSE 'LOW' END));
  INSERT INTO public.admin_policy_comparisons(actor,key_hash,payload_hash,result) VALUES(principal.principal_id,k,h,result);
  INSERT INTO public.backend_release_audit(kind,subject_id,action,actor,revision,digest,reason_code)
   VALUES('SIMULATION',k,'COMPARE',principal.principal_id,1,h,'LOCAL_POLICY_COMPARISON');
  RETURN result;
 ELSIF action='QUARANTINE' THEN
  PERFORM 1 FROM public.case_feedback f JOIN public.case_reviewers r USING(request_id)
   WHERE f.feedback_id=(params->>'subject')::uuid AND r.principal_id=principal.principal_id AND f.revision=(params->>'revision')::int FOR SHARE;
  IF NOT FOUND THEN RETURN '{"error":"CONFLICT"}';END IF;
  INSERT INTO public.admin_feedback_quarantine(feedback_id,actor,revision) VALUES((params->>'subject')::uuid,principal.principal_id,(params->>'revision')::int) ON CONFLICT DO NOTHING;
  IF NOT EXISTS(SELECT 1 FROM public.backend_release_audit b WHERE b.kind='FEEDBACK' AND b.subject_id=params->>'subject' AND b.action='QUARANTINE') THEN
   INSERT INTO public.backend_release_audit(kind,subject_id,action,actor,revision,digest,reason_code)
    VALUES('FEEDBACK',params->>'subject','QUARANTINE',principal.principal_id,(params->>'revision')::int,encode(sha256(convert_to(params::text,'UTF8')),'hex'),'REVIEW_REQUESTED');
  END IF;
  RETURN jsonb_build_object('status','QUARANTINED','subject',params->>'subject');
 ELSIF action<>'READ' THEN RETURN '{"error":"INVALID"}';
 END IF;
 IF sec='session' THEN
  rows:=jsonb_build_array(jsonb_build_object('id',principal.principal_id,'role',principal.role,'grants',grants,'expires_at',principal.expires_at,
   'raw_ttl_seconds',600,'runtime_mutable',false));
 ELSIF sec='catalog' THEN
  SELECT coalesce(jsonb_agg(document||jsonb_build_object('digest',digest,'created_at',created_at) ORDER BY id),'[]')
   INTO rows FROM public.admin_catalog WHERE created_at<=stamp AND (params->>'kind' IS NULL OR kind=params->>'kind');
 ELSIF sec='ops' THEN
  SELECT coalesce(jsonb_agg(to_jsonb(x) ORDER BY x.created_at DESC,x.id),'[]') INTO rows
   FROM(SELECT trace_id::text id,method,route,status::text state,duration_ms,created_at,release_id,snapshot_hash,state_version,stop_code,phase
    FROM public.backend_request_traces WHERE created_at<=stamp AND created_at>clock_timestamp()-interval '7 days')x;
 ELSIF sec IN ('sessions','agentops') THEN
  SELECT coalesce(jsonb_agg(to_jsonb(x) ORDER BY x.id),'[]') INTO rows FROM(
   SELECT c.request_id id,c.state_version,c.updated_at,
    c.snapshot#>>'{state,last_result,processing_status}' state,c.snapshot#>>'{state,last_result,processing_reason}' reason,
    c.snapshot#>'{state,last_result,trace}' trace,c.snapshot#>'{state,last_result,turns_used}' turns_used,
    NULL::numeric token_usage,NULL::numeric cost,
    jsonb_build_object('test_only',true,'scope','SOFTWARE_INTERNAL') provenance
    FROM public.core_sessions c JOIN public.analysis_requests a USING(request_id)
    WHERE c.updated_at<=stamp AND a.expires_at>clock_timestamp())x;
 ELSIF sec='releases' THEN
  SELECT coalesce(jsonb_agg(to_jsonb(x) ORDER BY x.kind,x.id),'[]') INTO rows FROM(
   SELECT 'PRODUCT' kind,release_id id,state,revision,digest,created_at FROM public.product_releases WHERE created_at<=stamp
   UNION ALL
   SELECT 'KN',kb_version,backend_state,backend_revision,backend_digest,created_at FROM public.knowledge_releases
    WHERE backend_state<>'LEGACY' AND created_at<=stamp)x;
 ELSIF sec='sources' THEN
  SELECT coalesce(jsonb_agg(to_jsonb(x) ORDER BY x.id),'[]') INTO rows FROM(
   SELECT b.source_id id,b.kb_version,b.title,b.source_url,b.source_locator,b.rights_record,b.content_sha256,
    r.backend_state state,r.rights_until,b.retrieved_at,NULL::date effective_from,NULL::date effective_until
   FROM public.knowledge_base b JOIN public.knowledge_releases r USING(kb_version)
   WHERE r.backend_state<>'LEGACY' AND b.retrieved_at<=stamp)x;
 ELSIF sec='audit' THEN
  SELECT coalesce(jsonb_agg(to_jsonb(x) ORDER BY x.created_at DESC,x.id),'[]') INTO rows FROM(
   SELECT b.event_id::text id,b.kind,b.subject_id,b.action,b.actor,b.revision,b.digest,b.reason_code,b.created_at FROM public.backend_release_audit b WHERE b.created_at<=stamp)x;
 ELSIF sec='feedback' THEN
  SELECT coalesce(jsonb_agg(to_jsonb(x) ORDER BY x.created_at DESC,x.id),'[]') INTO rows FROM(
   SELECT f.feedback_id::text id,f.request_id,f.p1_id,f.input_revision,f.category,f.note,f.revision,f.status state,f.created_at,
    f.reason,f.conclusion,f.resolved_at,(q.feedback_id IS NOT NULL) quarantined
   FROM public.case_feedback f JOIN public.case_reviewers r USING(request_id)
   LEFT JOIN public.admin_feedback_quarantine q USING(feedback_id)
   WHERE r.principal_id=principal.principal_id AND f.created_at<=stamp)x;
 ELSE RETURN '{"error":"INVALID"}';
 END IF;
 SELECT coalesce(jsonb_agg(value ORDER BY ord),'[]') INTO filtered FROM jsonb_array_elements(rows) WITH ORDINALITY e(value,ord)
 WHERE (params->>'subject' IS NULL OR value->>'id'=params->>'subject' OR value->>'subject_id'=params->>'subject')
 AND (params->>'kind' IS NULL OR sec='catalog' OR value->>'kind'=params->>'kind')
 AND (params->>'state' IS NULL OR value->>'state'=params->>'state')
 AND (params->>'search' IS NULL OR position(lower(params->>'search') IN lower(value::text))>0);
 n:=jsonb_array_length(filtered);
 IF n>10000 THEN RETURN '{"error":"QUOTA"}';END IF;
 INSERT INTO public.admin_query_snapshots(actor,filters,rows,as_of) VALUES(principal.principal_id,params-ARRAY['offset','snapshot_id','as_of'],filtered,stamp) RETURNING id INTO sid;
 SELECT coalesce(jsonb_agg(value ORDER BY ord),'[]') INTO rows FROM jsonb_array_elements(filtered) WITH ORDINALITY e(value,ord) WHERE ord>off AND ord<=off+50;
 RETURN jsonb_build_object('items',rows,'total',n,'offset',off,'next_offset',CASE WHEN off+50<n THEN off+50 ELSE NULL END,
 'as_of',stamp,'snapshot_id',sid,'applied_filters',params-'offset','summary',jsonb_build_object('sample_count',n,
 'mean_duration_ms',(SELECT avg((v->>'duration_ms')::numeric) FROM jsonb_array_elements(filtered) v WHERE v ? 'duration_ms')));
END $$;
REVOKE ALL ON FUNCTION eng01_admin_workbench(text,text,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_admin_workbench(text,text,jsonb) TO eng01_app;
