CREATE TABLE batch_jobs(
 job_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),principal_id UUID NOT NULL REFERENCES case_principals,
 key_hash TEXT NOT NULL CHECK(key_hash ~ '^[a-f0-9]{64}$'),body_hash TEXT NOT NULL CHECK(body_hash ~ '^[a-f0-9]{64}$'),binding JSONB NOT NULL,
 status TEXT NOT NULL DEFAULT 'QUEUED' CHECK(status IN ('QUEUED','RUNNING','SUCCEEDED','PARTIAL','FAILED','CANCELLED','EXPIRED')),
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),expires_at TIMESTAMPTZ NOT NULL DEFAULT now()+interval '10 minutes',
 UNIQUE(principal_id,key_hash));
CREATE INDEX batch_jobs_expiry ON batch_jobs(expires_at);
CREATE TABLE batch_rows(
 job_id UUID NOT NULL REFERENCES batch_jobs ON DELETE CASCADE,row_id TEXT NOT NULL CHECK(length(row_id) BETWEEN 1 AND 64),row_index INTEGER NOT NULL CHECK(row_index BETWEEN 0 AND 99),
 raw JSONB,status TEXT NOT NULL CHECK(status IN ('QUEUED','RUNNING','COMPLETED','INVALID','UNAVAILABLE','FAILED','CANCELLED','EXPIRED')),
 error_code TEXT CHECK(error_code IN ('VALIDATION_ERROR','COMPONENT_UNAVAILABLE','PROCESSING_UNAVAILABLE','RELEASE_UNAVAILABLE')),
 request_id TEXT,result JSONB,lease_token UUID,lease_until TIMESTAMPTZ,PRIMARY KEY(job_id,row_id),UNIQUE(job_id,row_index));
CREATE INDEX batch_rows_claim ON batch_rows(status,lease_until);
CREATE TABLE backend_request_traces(
 trace_id UUID PRIMARY KEY,principal_id UUID,method TEXT NOT NULL CHECK(method IN ('GET','POST','PATCH','DELETE','PUT','OTHER')),
 route TEXT NOT NULL CHECK(length(route)<=160 AND route ~ '^[A-Za-z0-9/{}/_.:-]+$'),
 status INTEGER NOT NULL CHECK(status BETWEEN 100 AND 599),duration_ms DOUBLE PRECISION NOT NULL CHECK(duration_ms>=0 AND duration_ms<100000000),
 release_id TEXT CHECK(length(release_id)<=160),snapshot_hash TEXT CHECK(length(snapshot_hash)<=160),state_version INTEGER,
 stop_code TEXT CHECK(length(stop_code)<=64),phase TEXT NOT NULL DEFAULT 'HTTP_HANDLER' CHECK(phase='HTTP_HANDLER'),
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp());
CREATE INDEX backend_trace_time ON backend_request_traces(created_at);
REVOKE ALL ON batch_jobs,batch_rows,backend_request_traces FROM PUBLIC,eng01_app,eng01_maintenance;

CREATE FUNCTION eng01_batch_create(credential TEXT,p_key TEXT,p_hash TEXT,p_rows JSONB,p_binding JSONB) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID;prior public.batch_jobs%ROWTYPE;job UUID;entry JSONB;idx INTEGER:=0;
BEGIN
 actor:=public.eng01_backend_actor(credential,'OWNER');IF actor IS NULL THEN RETURN '{"error":"UNAUTHENTICATED"}';END IF;
 PERFORM pg_advisory_xact_lock(1700120002);
 SELECT * INTO prior FROM public.batch_jobs WHERE principal_id=actor AND key_hash=p_key;
 IF FOUND THEN
  IF prior.body_hash<>p_hash OR prior.binding<>p_binding THEN RETURN '{"error":"CONFLICT"}';END IF;
  RETURN jsonb_build_object('job_id',prior.job_id,'status',prior.status,'replay',true);
 END IF;
 IF (SELECT count(*) FROM public.batch_jobs WHERE principal_id=actor AND status IN ('QUEUED','RUNNING') AND expires_at>clock_timestamp())>=2
 OR (SELECT count(*) FROM public.batch_jobs WHERE status IN ('QUEUED','RUNNING') AND expires_at>clock_timestamp())>=10 THEN RETURN '{"error":"QUOTA"}';END IF;
 IF jsonb_typeof(p_rows) IS DISTINCT FROM 'array' OR jsonb_array_length(p_rows) NOT BETWEEN 1 AND 100 OR octet_length(p_rows::text)>1200000 THEN RETURN '{"error":"INVALID"}';END IF;
 INSERT INTO public.batch_jobs(principal_id,key_hash,body_hash,binding) VALUES(actor,p_key,p_hash,p_binding) RETURNING job_id INTO job;
 FOR entry IN SELECT * FROM jsonb_array_elements(p_rows) LOOP
  INSERT INTO public.batch_rows(job_id,row_id,row_index,raw,status,error_code)
   VALUES(job,entry->>'row_id',idx,entry->'payload',CASE WHEN entry->>'error_code' IS NULL THEN 'QUEUED' ELSE 'INVALID' END,entry->>'error_code');idx:=idx+1;
 END LOOP;
 IF NOT EXISTS(SELECT 1 FROM public.batch_rows WHERE job_id=job AND status='QUEUED') THEN UPDATE public.batch_jobs SET status='FAILED' WHERE job_id=job;END IF;
 RETURN jsonb_build_object('job_id',job,'status',(SELECT status FROM public.batch_jobs WHERE job_id=job),'replay',false);
END $$;

CREATE FUNCTION eng01_batch_access(credential TEXT,p_job UUID,action TEXT) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID;job public.batch_jobs%ROWTYPE;rows JSONB;
BEGIN
 actor:=public.eng01_backend_actor(credential,'OWNER');IF actor IS NULL THEN RETURN '{"error":"UNAUTHENTICATED"}';END IF;
 IF action='LIST' THEN RETURN jsonb_build_object('jobs',coalesce((SELECT jsonb_agg(j) FROM
  (SELECT job_id,status,created_at,expires_at FROM public.batch_jobs WHERE principal_id=actor ORDER BY created_at DESC LIMIT 100) j),'[]'::jsonb));END IF;
 SELECT * INTO job FROM public.batch_jobs WHERE job_id=p_job AND principal_id=actor FOR UPDATE;
 IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}';END IF;
 IF action NOT IN ('READ','CANCEL') THEN RETURN '{"error":"INVALID"}';END IF;
 IF job.expires_at<=clock_timestamp() THEN RETURN jsonb_build_object('job_id',job.job_id,'status','EXPIRED','rows','[]'::jsonb,'binding',job.binding);END IF;
 IF action='CANCEL' AND job.status IN ('QUEUED','RUNNING') THEN
  UPDATE public.batch_jobs SET status='CANCELLED' WHERE job_id=p_job;job.status:='CANCELLED';
  UPDATE public.batch_rows SET status='CANCELLED',raw=NULL WHERE job_id=p_job AND status='QUEUED';
 END IF;
 SELECT coalesce(jsonb_agg(jsonb_build_object('row_id',r.row_id,'status',CASE WHEN r.request_id IS NOT NULL AND NOT EXISTS(
  SELECT 1 FROM public.case_owners o JOIN public.analysis_requests q USING(request_id) WHERE o.request_id=r.request_id AND o.principal_id=actor
   AND q.expires_at>clock_timestamp() AND EXISTS(SELECT 1 FROM public.analysis_sources s WHERE s.request_id=q.request_id AND s.content IS NOT NULL AND s.expires_at>clock_timestamp())) THEN 'EXPIRED' ELSE r.status END,
  'error_code',r.error_code,'result',CASE WHEN r.request_id IS NULL OR EXISTS(SELECT 1 FROM public.case_owners o JOIN public.analysis_requests q USING(request_id)
    WHERE o.request_id=r.request_id AND o.principal_id=actor AND q.expires_at>clock_timestamp() AND EXISTS(SELECT 1 FROM public.analysis_sources s WHERE s.request_id=q.request_id AND s.content IS NOT NULL AND s.expires_at>clock_timestamp())) THEN r.result ELSE NULL END) ORDER BY r.row_index),'[]'::jsonb)
 INTO rows FROM public.batch_rows r WHERE r.job_id=p_job;
 RETURN jsonb_build_object('job_id',job.job_id,'status',job.status,'rows',rows,'binding',job.binding);
END $$;

CREATE FUNCTION eng01_batch_claim() RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE item public.batch_rows%ROWTYPE;job public.batch_jobs%ROWTYPE;credential TEXT;token UUID;
BEGIN
 SELECT r.* INTO item FROM public.batch_rows r JOIN public.batch_jobs j USING(job_id) JOIN public.case_principals p USING(principal_id)
 WHERE j.status IN ('QUEUED','RUNNING') AND j.expires_at>clock_timestamp() AND NOT p.revoked AND p.expires_at>clock_timestamp()
 AND r.raw IS NOT NULL AND (r.status='QUEUED' OR (r.status='RUNNING' AND r.lease_until<=clock_timestamp()))
 ORDER BY j.created_at,r.row_index FOR UPDATE OF r SKIP LOCKED LIMIT 1;
 IF NOT FOUND THEN RETURN '{"empty": true}';END IF;
 SELECT * INTO job FROM public.batch_jobs WHERE job_id=item.job_id FOR UPDATE;
 IF job.status NOT IN ('QUEUED','RUNNING') THEN RETURN '{"empty": true}';END IF;
 token:=gen_random_uuid();UPDATE public.batch_rows SET status='RUNNING',lease_token=token,lease_until=clock_timestamp()+interval '30 seconds' WHERE job_id=item.job_id AND row_id=item.row_id;
 UPDATE public.batch_jobs SET status='RUNNING' WHERE job_id=item.job_id;
 SELECT credential_sha256 INTO credential FROM public.case_principals WHERE principal_id=job.principal_id AND NOT revoked AND expires_at>clock_timestamp() FOR SHARE;
 RETURN jsonb_build_object('job_id',job.job_id,'row_id',item.row_id,'payload',item.raw,'lease_token',token,'credential_hash',credential,'binding',job.binding,'expires_at',job.expires_at);
END $$;

CREATE FUNCTION eng01_batch_finish(p_job UUID,p_row TEXT,p_token UUID,p_status TEXT,p_error TEXT,p_result JSONB,p_request TEXT) RETURNS BOOLEAN
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE job public.batch_jobs%ROWTYPE;
BEGIN
 SELECT * INTO job FROM public.batch_jobs WHERE job_id=p_job FOR UPDATE;
 IF NOT FOUND OR job.expires_at<=clock_timestamp() OR NOT EXISTS(SELECT 1 FROM public.case_principals WHERE principal_id=job.principal_id AND NOT revoked AND expires_at>clock_timestamp()) THEN RETURN false;END IF;
 IF p_status NOT IN ('COMPLETED','UNAVAILABLE','FAILED') THEN RETURN false;END IF;
 IF p_request IS NOT NULL AND NOT EXISTS(SELECT 1 FROM public.case_owners WHERE request_id=p_request AND principal_id=job.principal_id) THEN RETURN false;END IF;
 UPDATE public.batch_rows SET status=p_status,error_code=p_error,result=p_result,request_id=p_request,raw=NULL,lease_until=NULL
 WHERE job_id=p_job AND row_id=p_row AND lease_token=p_token AND status='RUNNING' AND lease_until>clock_timestamp();
 IF NOT FOUND THEN RETURN false;END IF;
 IF job.status<>'CANCELLED' AND NOT EXISTS(SELECT 1 FROM public.batch_rows WHERE job_id=p_job AND status IN ('QUEUED','RUNNING')) THEN
  UPDATE public.batch_jobs SET status=CASE WHEN NOT EXISTS(SELECT 1 FROM public.batch_rows WHERE job_id=p_job AND status<>'COMPLETED') THEN 'SUCCEEDED'
   WHEN EXISTS(SELECT 1 FROM public.batch_rows WHERE job_id=p_job AND request_id IS NOT NULL) THEN 'PARTIAL' ELSE 'FAILED' END WHERE job_id=p_job;
 END IF;RETURN true;
END $$;

CREATE FUNCTION eng01_backend_purge(p_limit INTEGER) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE n INTEGER;tr INTEGER;au INTEGER;md INTEGER;bindings INTEGER;expired UUID[];
BEGIN
 IF p_limit NOT BETWEEN 1 AND 1000 THEN RAISE EXCEPTION 'Invalid purge limit';END IF;
 SELECT array_agg(job_id) INTO expired FROM(SELECT j.job_id FROM public.batch_jobs j WHERE j.expires_at<=clock_timestamp()
 AND (j.status<>'EXPIRED' OR EXISTS(SELECT 1 FROM public.batch_rows r WHERE r.job_id=j.job_id AND (r.raw IS NOT NULL OR r.result IS NOT NULL)))
 ORDER BY j.expires_at FOR UPDATE SKIP LOCKED LIMIT p_limit) x;
 UPDATE public.batch_rows SET raw=NULL,result=NULL,status='EXPIRED' WHERE job_id=ANY(expired) AND (raw IS NOT NULL OR result IS NOT NULL);GET DIAGNOSTICS n=ROW_COUNT;
 UPDATE public.batch_jobs SET status='EXPIRED' WHERE job_id=ANY(expired);
 DELETE FROM public.backend_request_traces WHERE trace_id IN(SELECT trace_id FROM public.backend_request_traces WHERE created_at<clock_timestamp()-interval '7 days' LIMIT p_limit);GET DIAGNOSTICS tr=ROW_COUNT;
 DELETE FROM public.backend_release_audit WHERE event_id IN(SELECT event_id FROM public.backend_release_audit WHERE created_at<clock_timestamp()-interval '90 days' LIMIT p_limit);GET DIAGNOSTICS au=ROW_COUNT;
 DELETE FROM public.batch_jobs WHERE job_id IN(SELECT job_id FROM public.batch_jobs WHERE created_at<clock_timestamp()-interval '30 days' LIMIT p_limit);GET DIAGNOSTICS md=ROW_COUNT;
 DELETE FROM public.backend_case_bindings WHERE request_id IN(SELECT b.request_id FROM public.backend_case_bindings b JOIN public.analysis_requests r USING(request_id)
 WHERE r.created_at<clock_timestamp()-interval '30 days' LIMIT p_limit);GET DIAGNOSTICS bindings=ROW_COUNT;
 RETURN jsonb_build_object('batch_rows_purged',n,'traces_purged',tr,'audit_purged',au,'jobs_deleted',md,'bindings_deleted',bindings);
END $$;

CREATE FUNCTION eng01_trace_observe(credential TEXT,p_trace UUID,p_method TEXT,p_route TEXT,p_status INTEGER,p_duration DOUBLE PRECISION,p_meta JSONB) RETURNS BOOLEAN
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID;bind JSONB;snap JSONB;version INTEGER;
BEGIN
 SELECT principal_id INTO actor FROM public.case_principals WHERE credential_sha256=credential AND NOT revoked AND expires_at>clock_timestamp();
 IF EXISTS(SELECT 1 FROM public.case_owners o JOIN public.analysis_requests q USING(request_id)
 WHERE o.request_id=p_meta->>'request_id' AND o.principal_id=actor AND q.expires_at>clock_timestamp()) THEN
  SELECT c.snapshot,c.state_version INTO snap,version FROM public.core_sessions c WHERE c.request_id=p_meta->>'request_id';
  SELECT binding INTO bind FROM public.backend_case_bindings WHERE request_id=p_meta->>'request_id';
 END IF;
 INSERT INTO public.backend_request_traces(trace_id,principal_id,method,route,status,duration_ms,release_id,snapshot_hash,state_version,stop_code)
 VALUES(p_trace,actor,p_method,p_route,p_status,p_duration,coalesce(bind->>'release_id',p_meta->>'release_id'),snap#>>'{state,last_result,snapshot_hash}',version,coalesce(p_meta->>'stop_code',snap#>>'{state,last_result,trace,-1,step_code}')) ON CONFLICT DO NOTHING;
 RETURN true;
END $$;

CREATE FUNCTION eng01_operations(credential TEXT,p_filter JSONB) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID;items JSONB;total BIGINT;errors BIGINT;mean_ms FLOAT8;
BEGIN
 actor:=public.eng01_backend_actor(credential,'OPS_READ');IF actor IS NULL THEN RETURN '{"error":"FORBIDDEN"}';END IF;
 WITH chosen AS(SELECT trace_id,method,route,status,duration_ms,created_at,release_id,snapshot_hash,state_version,stop_code,phase FROM public.backend_request_traces
 WHERE created_at>=greatest(coalesce((p_filter->>'from')::timestamptz,clock_timestamp()-interval '7 days'),clock_timestamp()-interval '7 days')
 AND created_at<=coalesce((p_filter->>'until')::timestamptz,clock_timestamp())
 AND (p_filter->>'route' IS NULL OR route=p_filter->>'route') AND (p_filter->>'status' IS NULL OR status=(p_filter->>'status')::int)
 AND (p_filter->>'trace_id' IS NULL OR trace_id=(p_filter->>'trace_id')::uuid))
 SELECT count(*),count(*) FILTER(WHERE status>=500),avg(duration_ms),coalesce((SELECT jsonb_agg(x) FROM(SELECT * FROM chosen ORDER BY created_at DESC,trace_id LIMIT 1000)x),'[]'::jsonb)
 INTO total,errors,mean_ms,items FROM chosen;
 RETURN jsonb_build_object('total',total,'errors',errors,'error_rate',CASE WHEN total=0 THEN NULL ELSE errors::float/total END,'mean_duration_ms',mean_ms,'items',items,'truncated',total>1000);
END $$;
REVOKE ALL ON FUNCTION eng01_batch_create(text,text,text,jsonb,jsonb),eng01_batch_access(text,uuid,text),eng01_batch_claim(),eng01_batch_finish(uuid,text,uuid,text,text,jsonb,text),eng01_backend_purge(integer),eng01_trace_observe(text,uuid,text,text,integer,double precision,jsonb),eng01_operations(text,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_batch_create(text,text,text,jsonb,jsonb),eng01_batch_access(text,uuid,text),eng01_trace_observe(text,uuid,text,text,integer,double precision,jsonb),eng01_operations(text,jsonb) TO eng01_app;
GRANT EXECUTE ON FUNCTION eng01_batch_claim(),eng01_batch_finish(uuid,text,uuid,text,text,jsonb,text),eng01_backend_purge(integer) TO eng01_maintenance;

CREATE FUNCTION eng01_reference_status(credential TEXT,request TEXT) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID;snap JSONB;items JSONB;
BEGIN
 actor:=public.eng01_core_owner(credential,request);
 IF actor IS NULL THEN RETURN '{"error":"NOT_FOUND"}';END IF;
 SELECT snapshot INTO snap FROM public.core_sessions WHERE request_id=request;
 IF snap IS NULL THEN RETURN '{"error":"NOT_FOUND"}';END IF;
 SELECT coalesce(jsonb_agg(jsonb_build_object('target_id',t->>'target_id','release',t#>>'{reference_context,release}',
  'historical_status',t#>>'{reference_context,status}',
  'current_source_status',CASE WHEN r.backend_state='REVOKED' THEN 'REVOKED' WHEN r.rights_until<=clock_timestamp() THEN 'RIGHTS_EXPIRED'
   WHEN r.backend_state='PUBLISHED' AND r.rights_until>clock_timestamp() THEN 'ACTIVE' ELSE 'UNKNOWN' END)),'[]'::jsonb)
 INTO items FROM jsonb_array_elements(snap#>'{state,last_result,targets}') t
 LEFT JOIN public.knowledge_releases r ON r.kb_version=t#>>'{reference_context,release}' WHERE t#>>'{reference_context,release}' IS NOT NULL;
 RETURN jsonb_build_object('request_id',request,'references',items);
END $$;
REVOKE ALL ON FUNCTION eng01_reference_status(text,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_reference_status(text,text) TO eng01_app;
