-- Assessment creation retains the original upload deadline atomically. The GUC
-- is only a carrier: every use validates the private lease and live owner in DB.
CREATE FUNCTION eng01_batch_origin_guard() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE origin JSONB;deadline TIMESTAMPTZ;
BEGIN
 IF coalesce(current_setting('eng01.batch_origin',true),'')='' THEN RETURN NEW;END IF;
 origin:=current_setting('eng01.batch_origin',true)::jsonb;
 SELECT least(j.expires_at,j.created_at+interval '10 minutes') INTO deadline
 FROM public.batch_jobs j JOIN public.batch_rows r USING(job_id) JOIN public.case_principals p USING(principal_id)
 WHERE j.job_id=(origin->>'job_id')::uuid AND r.row_id=origin->>'row_id' AND r.lease_token=(origin->>'lease_token')::uuid
 AND r.status='RUNNING' AND r.lease_until>clock_timestamp() AND j.status IN ('RUNNING','CANCELLED')
 AND j.expires_at>clock_timestamp() AND NOT p.revoked AND p.expires_at>clock_timestamp() AND p.role='OWNER'
 AND p.credential_sha256=origin->>'credential_hash' AND origin->>'request_id'=NEW.request_id FOR SHARE OF j,r,p;
 IF NOT FOUND OR deadline<=clock_timestamp() THEN RAISE EXCEPTION 'Batch origin unavailable' USING ERRCODE='40001';END IF;
 NEW.expires_at:=least(NEW.expires_at,deadline);RETURN NEW;
END $$;
CREATE TRIGGER backend_batch_origin_expiry BEFORE INSERT ON analysis_requests FOR EACH ROW EXECUTE FUNCTION eng01_batch_origin_guard();
REVOKE ALL ON FUNCTION eng01_batch_origin_guard() FROM PUBLIC;

CREATE FUNCTION eng01_batch_assessment(credential TEXT,operation TEXT,requested TEXT,key_hash TEXT,payload_hash TEXT,
 parent TEXT,expected INTEGER,proposed TEXT,input JSONB,output JSONB,sources JSONB,origin JSONB) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE job public.batch_jobs%ROWTYPE;item public.batch_rows%ROWTYPE;actor UUID;deadline TIMESTAMPTZ;prior TEXT;result JSONB;expected_key TEXT;
BEGIN
 actor:=public.eng01_backend_actor(credential,'OWNER');IF actor IS NULL THEN RETURN '{"error":"UNAUTHENTICATED"}';END IF;
 SELECT * INTO job FROM public.batch_jobs WHERE job_id=(origin->>'job_id')::uuid AND principal_id=actor FOR SHARE;
 IF NOT FOUND OR job.expires_at<=clock_timestamp() OR job.status NOT IN ('RUNNING','CANCELLED') THEN RETURN '{"error":"NOT_FOUND"}';END IF;
 SELECT * INTO item FROM public.batch_rows WHERE job_id=job.job_id AND row_id=origin->>'row_id'
 AND lease_token=(origin->>'lease_token')::uuid AND status='RUNNING' AND lease_until>clock_timestamp() FOR SHARE;
 IF NOT FOUND OR operation NOT IN ('LOOKUP','CREATE') OR parent IS NOT NULL OR expected IS NOT NULL THEN RETURN '{"error":"NOT_FOUND"}';END IF;
 expected_key:=encode(sha256(convert_to('batch-'||encode(sha256(convert_to(job.job_id::text,'UTF8')||decode('00','hex')||convert_to(item.row_id,'UTF8')),'hex'),'UTF8')),'hex');
 IF key_hash IS DISTINCT FROM expected_key THEN RETURN '{"error":"CONFLICT"}';END IF;
 IF operation='CREATE' AND input IS DISTINCT FROM (item.raw-ARRAY['parent_request_id','expected_input_revision']) THEN RETURN '{"error":"CONFLICT"}';END IF;
 deadline:=least(job.expires_at,job.created_at+interval '10 minutes');
 prior:=coalesce(current_setting('eng01.batch_origin',true),'');
 PERFORM set_config('eng01.batch_origin',(origin||jsonb_build_object('credential_hash',credential,'request_id',proposed))::text,true);
 result:=public.eng01_assessment(credential,operation,requested,key_hash,payload_hash,parent,expected,proposed,input,output,sources);
 PERFORM set_config('eng01.batch_origin',prior,true);
 IF NOT(result ? 'missing') AND NOT(result ? 'error') AND (
  EXISTS(SELECT 1 FROM public.analysis_requests WHERE request_id=result->>'request_id' AND expires_at>deadline)
  OR EXISTS(SELECT 1 FROM public.analysis_sources WHERE request_id=result->>'request_id' AND expires_at>deadline))
 THEN RAISE EXCEPTION 'Batch raw deadline mismatch' USING ERRCODE='40001';END IF;
 IF deadline<=clock_timestamp() OR item.lease_until<=clock_timestamp() THEN RAISE EXCEPTION 'Batch origin expired during creation' USING ERRCODE='40001';END IF;
 RETURN result;
END $$;
REVOKE ALL ON FUNCTION eng01_batch_assessment(text,text,text,text,text,text,integer,text,jsonb,jsonb,jsonb,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_batch_assessment(text,text,text,text,text,text,integer,text,jsonb,jsonb,jsonb,jsonb) TO eng01_app;
