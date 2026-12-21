ALTER TABLE backend_request_traces ADD COLUMN traffic_kind TEXT NOT NULL DEFAULT 'UNCLASSIFIED'
 CHECK(traffic_kind IN ('UNCLASSIFIED','RUNTIME','SIMULATED'));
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
  scope:=CASE WHEN sec IN ('sources','releases','release-detail') THEN 'KN_REVIEW' ELSE 'OPS_READ' END;
  IF sec IN ('sources','releases','release-detail') AND NOT(grants ?| ARRAY['KN_PREPARE','KN_REVIEW','RELEASE_ADMIN']) THEN RETURN '{"error":"FORBIDDEN"}';END IF;
  IF sec NOT IN ('session','sources','releases','release-detail') AND action='READ' AND NOT(grants ? 'OPS_READ') THEN RETURN '{"error":"FORBIDDEN"}';END IF;
 ELSIF principal.role='CASE_REVIEWER' AND sec IN ('session','feedback','feedback-detail') AND action='READ' THEN NULL;
 ELSIF principal.role='CASE_REVIEWER' AND action='QUARANTINE' THEN NULL;
 ELSE RETURN '{"error":"FORBIDDEN"}';END IF;
 stamp:=least(coalesce((params->>'as_of')::timestamptz,clock_timestamp()),clock_timestamp());
 IF off<0 OR off>100000 THEN RETURN '{"error":"INVALID"}';END IF;
 DELETE FROM public.admin_query_snapshots WHERE expires_at<=clock_timestamp();
 DELETE FROM public.admin_policy_comparisons WHERE created_at<clock_timestamp()-interval '30 days';
 IF action='READ' AND params->>'snapshot_id' IS NOT NULL THEN
  SELECT * INTO cache FROM public.admin_query_snapshots WHERE id=(params->>'snapshot_id')::uuid AND actor=principal.principal_id AND expires_at>clock_timestamp();
  IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}';END IF;
  IF sec IN ('feedback','feedback-detail') AND EXISTS(
    SELECT 1 FROM jsonb_array_elements(cache.rows) v
    WHERE NOT EXISTS(SELECT 1 FROM public.case_feedback f JOIN public.case_reviewers r USING(request_id)
      JOIN public.analysis_requests a USING(request_id)
      WHERE f.feedback_id::text=v->>'id' AND r.principal_id=principal.principal_id AND a.expires_at>clock_timestamp() AND a.caller_mode='kltn_workbench'))
    THEN RETURN '{"error":"NOT_FOUND"}';END IF;
  IF sec IN ('sessions','agentops') AND EXISTS(SELECT 1 FROM jsonb_array_elements(cache.rows) v
    WHERE NOT EXISTS(SELECT 1 FROM public.analysis_requests a WHERE a.request_id=v->>'id' AND a.expires_at>clock_timestamp()))
    THEN RETURN '{"error":"NOT_FOUND"}';END IF;
  IF sec IN ('feedback-detail','release-detail') THEN RETURN '{"error":"NOT_FOUND"}';END IF;
  IF cache.filters IS DISTINCT FROM params-ARRAY['offset','snapshot_id','as_of'] THEN RETURN '{"error":"CONFLICT"}';END IF;
  n:=jsonb_array_length(cache.rows);
  SELECT coalesce(jsonb_agg(value ORDER BY ord),'[]') INTO rows FROM jsonb_array_elements(cache.rows) WITH ORDINALITY e(value,ord) WHERE ord>off AND ord<=off+50;
  RETURN jsonb_build_object('items',rows,'total',n,'offset',off,'next_offset',CASE WHEN off+50<n THEN off+50 ELSE NULL END,'as_of',cache.as_of,'snapshot_id',cache.id,
   'applied_filters',cache.filters,'summary',jsonb_build_object('sample_count',n,'errors',CASE WHEN sec='ops' THEN (SELECT count(*) FROM jsonb_array_elements(cache.rows) v WHERE (v->>'state')::int>=500) ELSE NULL END,'mean_duration_ms',(SELECT avg((v->>'duration_ms')::numeric) FROM jsonb_array_elements(cache.rows) v WHERE v ? 'duration_ms')));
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
  PERFORM 1 FROM public.case_feedback f JOIN public.case_reviewers r USING(request_id) JOIN public.analysis_requests a USING(request_id)
   WHERE f.feedback_id=(params->>'subject')::uuid AND r.principal_id=principal.principal_id AND f.revision=(params->>'revision')::int AND a.expires_at>clock_timestamp() AND a.caller_mode='kltn_workbench' FOR SHARE;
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
   FROM(SELECT trace_id::text id,method,route,status::text state,duration_ms,created_at,release_id,snapshot_hash,state_version,stop_code,phase,traffic_kind, 'ACTUAL_HTTP'::text measurement_kind
    FROM public.backend_request_traces WHERE created_at<=stamp AND created_at>clock_timestamp()-interval '7 days')x;
 ELSIF sec IN ('sessions','agentops') THEN
  SELECT coalesce(jsonb_agg(to_jsonb(x) ORDER BY x.id),'[]') INTO rows FROM(
   SELECT c.request_id id,c.state_version,c.updated_at,
    c.snapshot#>>'{state,last_result,processing_status}' state,c.snapshot#>>'{state,last_result,processing_reason}' reason,
    c.snapshot#>'{state,last_result,trace}' trace,c.snapshot#>'{state,last_result,turns_used}' turns_used,
    CASE WHEN c.snapshot#>'{state,agent_receipts}' IS NOT NULL THEN jsonb_array_length(c.snapshot#>'{state,agent_receipts}') ELSE NULL END tool_receipt_count,
    a.expires_at,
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
 ELSIF sec='release-detail' THEN
  IF params->>'kind'='PRODUCT' THEN
   SELECT jsonb_build_array(jsonb_build_object('id',p.release_id,'kind','PRODUCT','state',p.state,'revision',p.revision,'digest',p.digest,'document',p.manifest,
    'history',(SELECT coalesce(jsonb_agg(to_jsonb(b) ORDER BY b.event_id),'[]') FROM public.backend_release_audit b WHERE b.kind='PRODUCT' AND b.subject_id=p.release_id)))
    INTO rows FROM public.product_releases p WHERE p.release_id=params->>'subject';
  ELSE
   SELECT jsonb_build_array(jsonb_build_object('id',r.kb_version,'kind','KN','state',r.backend_state,'revision',r.backend_revision,'digest',r.backend_digest,
    'document',CASE WHEN r.rights_until>clock_timestamp() AND r.backend_state<>'REVOKED' THEN jsonb_build_object('rights_until',r.rights_until,'documents',
     (SELECT jsonb_agg(jsonb_build_object('source_id',b.source_id,'title',b.title,'text',b.content,'source_url',b.source_url,'source_locator',b.source_locator,'rights_record',b.rights_record) ORDER BY b.source_id)
      FROM public.knowledge_base b WHERE b.kb_version=r.kb_version)) ELSE NULL END,
    'history',(SELECT coalesce(jsonb_agg(to_jsonb(b) ORDER BY b.event_id),'[]') FROM public.backend_release_audit b WHERE b.kind='KN' AND b.subject_id=r.kb_version)))
    INTO rows FROM public.knowledge_releases r WHERE r.kb_version=params->>'subject' AND r.backend_state<>'LEGACY';
  END IF;
  rows:=coalesce(rows,'[]');
 ELSIF sec='feedback-detail' THEN
  SELECT coalesce(jsonb_agg(jsonb_build_object('id',f.feedback_id,'request_id',f.request_id,'input_revision',f.input_revision,
   'state',f.status,'revision',f.revision,'note',f.note,'expires_at',a.expires_at,'p1',to_jsonb(p),
   'sources',(SELECT coalesce(jsonb_agg(jsonb_build_object('source_id',s.source_id,'kind',s.kind,'content',s.content)),'[]') FROM public.analysis_sources s WHERE s.request_id=f.request_id AND s.expires_at>clock_timestamp()))),'[]')
   INTO rows FROM public.case_feedback f JOIN public.case_reviewers r USING(request_id)
   JOIN public.analysis_requests a USING(request_id) JOIN public.p1_assessments p ON p.p1_id=f.p1_id
   WHERE f.feedback_id::text=params->>'subject' AND r.principal_id=principal.principal_id AND a.expires_at>clock_timestamp() AND a.caller_mode='kltn_workbench';
 ELSIF sec='feedback' THEN
  SELECT coalesce(jsonb_agg(to_jsonb(x) ORDER BY x.created_at DESC,x.id),'[]') INTO rows FROM(
   SELECT f.feedback_id::text id,f.request_id,f.p1_id,f.input_revision,f.category,f.revision,f.status state,f.created_at,
    f.reason,f.conclusion,f.resolved_at,a.expires_at,(q.feedback_id IS NOT NULL) quarantined
   FROM public.case_feedback f JOIN public.case_reviewers r USING(request_id) JOIN public.analysis_requests a USING(request_id)
   LEFT JOIN public.admin_feedback_quarantine q USING(feedback_id)
   WHERE r.principal_id=principal.principal_id AND f.created_at<=stamp AND a.expires_at>clock_timestamp() AND a.caller_mode='kltn_workbench')x;
 ELSE RETURN '{"error":"INVALID"}';
 END IF;
 SELECT coalesce(jsonb_agg(value ORDER BY ord),'[]') INTO filtered FROM jsonb_array_elements(rows) WITH ORDINALITY e(value,ord)
 WHERE (params->>'subject' IS NULL OR value->>'id'=params->>'subject' OR value->>'subject_id'=params->>'subject')
 AND (params->>'kind' IS NULL OR sec IN ('catalog','release-detail') OR value->>'kind'=params->>'kind')
 AND (params->>'state' IS NULL OR value->>'state'=params->>'state')
 AND (params->>'cohort' IS NULL OR value->>'traffic_kind'=params->>'cohort')
 AND (params->>'from' IS NULL OR coalesce(value->>'created_at',value->>'updated_at')::timestamptz>=(params->>'from')::timestamptz)
 AND (params->>'until' IS NULL OR coalesce(value->>'created_at',value->>'updated_at')::timestamptz<=(params->>'until')::timestamptz)
 AND (params->>'search' IS NULL OR position(lower(params->>'search') IN lower(value::text))>0);
 n:=jsonb_array_length(filtered);
 IF n>10000 THEN RETURN '{"error":"QUOTA"}';END IF;
 IF sec NOT IN ('feedback-detail','release-detail') THEN
 INSERT INTO public.admin_query_snapshots(actor,filters,rows,as_of) VALUES(principal.principal_id,params-ARRAY['offset','snapshot_id','as_of'],filtered,stamp) RETURNING id INTO sid;
 ELSE sid:='00000000-0000-0000-0000-000000000000';END IF;
 SELECT coalesce(jsonb_agg(value ORDER BY ord),'[]') INTO rows FROM jsonb_array_elements(filtered) WITH ORDINALITY e(value,ord) WHERE ord>off AND ord<=off+50;
 RETURN jsonb_build_object('items',rows,'total',n,'offset',off,'next_offset',CASE WHEN off+50<n THEN off+50 ELSE NULL END,
 'as_of',stamp,'snapshot_id',sid,'applied_filters',params-'offset','summary',jsonb_build_object('sample_count',n,'errors',CASE WHEN sec='ops' THEN (SELECT count(*) FROM jsonb_array_elements(filtered) v WHERE (v->>'state')::int>=500) ELSE NULL END,
 'mean_duration_ms',(SELECT avg((v->>'duration_ms')::numeric) FROM jsonb_array_elements(filtered) v WHERE v ? 'duration_ms')));
END $$;
REVOKE ALL ON FUNCTION eng01_admin_workbench(text,text,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_admin_workbench(text,text,jsonb) TO eng01_app;

CREATE TABLE admin_release_commands(actor UUID NOT NULL REFERENCES case_principals,key_hash TEXT NOT NULL,
 payload_hash TEXT NOT NULL,receipt JSONB NOT NULL,created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),PRIMARY KEY(actor,key_hash));
REVOKE ALL ON admin_release_commands FROM PUBLIC,eng01_app;
CREATE FUNCTION eng01_admin_release(credential TEXT,key TEXT,action TEXT,kind TEXT,subject TEXT,payload JSONB) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor_id UUID;required TEXT;hashed TEXT;body_hash TEXT;prior public.admin_release_commands%ROWTYPE;result JSONB;
BEGIN
 required:=CASE WHEN kind='PRODUCT' THEN 'RELEASE_ADMIN' WHEN action IN ('CREATE','EDIT','SUBMIT') THEN 'KN_PREPARE' ELSE 'KN_REVIEW' END;
 actor_id:=public.eng01_backend_actor(credential,required);
 IF actor_id IS NULL THEN RETURN '{"error":"FORBIDDEN"}';END IF;
 IF length(key) NOT BETWEEN 1 AND 128 THEN RETURN '{"error":"INVALID"}';END IF;
 hashed:=encode(sha256(convert_to(key,'UTF8')),'hex');
 body_hash:=encode(sha256(convert_to(jsonb_build_array(action,kind,subject,payload)::text,'UTF8')),'hex');
 PERFORM pg_advisory_xact_lock(hashtextextended(actor_id::text||hashed,0));
 DELETE FROM public.admin_release_commands WHERE created_at<clock_timestamp()-interval '30 days';
 SELECT * INTO prior FROM public.admin_release_commands c WHERE c.actor=actor_id AND c.key_hash=hashed;
 IF FOUND THEN
  IF prior.payload_hash<>body_hash THEN RETURN '{"error":"CONFLICT"}';END IF;
  RETURN prior.receipt;
 END IF;
 result:=public.eng01_backend_release(credential,action,kind,subject,payload);
 IF result ? 'error' THEN RETURN result;END IF;
 INSERT INTO public.admin_release_commands(actor,key_hash,payload_hash,receipt) VALUES(actor_id,hashed,body_hash,result);
 RETURN result;
END $$;
REVOKE ALL ON FUNCTION eng01_admin_release(text,text,text,text,text,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_admin_release(text,text,text,text,text,jsonb) TO eng01_app;

ALTER FUNCTION eng01_backend_purge(integer) RENAME TO eng01_backend_purge_b08;
CREATE FUNCTION eng01_backend_purge(p_limit INTEGER) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE result JSONB;queries INTEGER;commands INTEGER;
BEGIN
 result:=public.eng01_backend_purge_b08(p_limit);
 DELETE FROM public.admin_query_snapshots WHERE id IN(
  SELECT id FROM public.admin_query_snapshots WHERE expires_at<=clock_timestamp() ORDER BY expires_at LIMIT greatest(1,least(p_limit,10000)));
 GET DIAGNOSTICS queries=ROW_COUNT;
 DELETE FROM public.admin_release_commands WHERE (actor,key_hash) IN(
  SELECT actor,key_hash FROM public.admin_release_commands WHERE created_at<clock_timestamp()-interval '30 days' LIMIT greatest(1,least(p_limit,10000)));
 GET DIAGNOSTICS commands=ROW_COUNT;
 DELETE FROM public.admin_policy_comparisons WHERE created_at<clock_timestamp()-interval '30 days';
 RETURN result||jsonb_build_object('admin_queries_deleted',queries,'admin_commands_deleted',commands);
END $$;
REVOKE ALL ON FUNCTION eng01_backend_purge(integer) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_backend_purge(integer) TO eng01_maintenance;
