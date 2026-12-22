CREATE TABLE pilot_state (
 singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 pilot_id uuid NOT NULL DEFAULT gen_random_uuid(), epoch bigint NOT NULL DEFAULT 0,
 state text NOT NULL DEFAULT 'PAUSED' CHECK(state IN ('PAUSED','RUNNING')),
 valid_until timestamptz NOT NULL DEFAULT clock_timestamp(),reason_code text NOT NULL DEFAULT 'INITIAL');
CREATE TABLE pilot_events (
 sequence bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 event_id uuid NOT NULL DEFAULT gen_random_uuid() UNIQUE,
 actor uuid, action text NOT NULL CHECK(action IN ('CONTROL','INCIDENT','DELETE_CASE','REVOKE_PRINCIPAL','REVOKE_TOKEN')), subject text CHECK(subject ~ '^([a-f0-9]{64}|[a-f0-9-]{36})$'), epoch bigint NOT NULL,
 revision integer NOT NULL DEFAULT 1, state text CHECK(state IN ('OPEN','CONTAINED','RESOLVED')), reason_code text NOT NULL CHECK(reason_code ~ '^[A-Z][A-Z0-9_]{0,63}$'),
 evidence_ref text CHECK(evidence_ref ~ '^[a-f0-9]{64}$'),next_block text CHECK(next_block ~ '^B(0[1-9]|10)$'),key_hash text CHECK(key_hash ~ '^[a-f0-9]{64}$'),payload_hash text CHECK(payload_hash ~ '^[a-f0-9]{64}$'),receipt jsonb,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),UNIQUE(actor,key_hash));
REVOKE ALL ON pilot_state,pilot_events FROM PUBLIC,eng01_app,eng01_maintenance;
CREATE FUNCTION eng01_pilot_admit() RETURNS bigint
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE s public.pilot_state%ROWTYPE;
BEGIN
 SELECT * INTO s FROM public.pilot_state WHERE singleton FOR SHARE;
 IF NOT FOUND THEN RETURN NULL;END IF;
 IF s.state<>'RUNNING' OR s.valid_until<=clock_timestamp() THEN RAISE EXCEPTION 'PILOT_PAUSED' USING ERRCODE='P0001';END IF;
 RETURN s.epoch;
END $$;
CREATE FUNCTION eng01_pilot_guard() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE e bigint;admitted text;
BEGIN
 e:=public.eng01_pilot_admit();
 IF e IS NULL THEN RETURN NEW;END IF;
 IF TG_TABLE_NAME IN ('core_sessions','core_commands') OR (TG_TABLE_NAME='analysis_requests' AND session_user='eng01_app') THEN
  admitted:=current_setting('eng01.pilot_epoch',true);
  IF admitted IS NULL OR admitted='' OR admitted::bigint<>e THEN RAISE EXCEPTION 'STALE_PILOT_EPOCH' USING ERRCODE='P0001';END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER pilot_intake BEFORE INSERT ON analysis_requests FOR EACH ROW EXECUTE FUNCTION eng01_pilot_guard();
CREATE TRIGGER pilot_core BEFORE INSERT OR UPDATE ON core_sessions FOR EACH ROW EXECUTE FUNCTION eng01_pilot_guard();
CREATE TRIGGER pilot_command BEFORE INSERT ON core_commands FOR EACH ROW EXECUTE FUNCTION eng01_pilot_guard();
CREATE TRIGGER pilot_batch BEFORE INSERT ON batch_jobs FOR EACH ROW EXECUTE FUNCTION eng01_pilot_guard();
CREATE FUNCTION eng01_pilot_operation(credential text,action text,p_key text,params jsonb) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
<<pilot>>
DECLARE actor uuid;s public.pilot_state%ROWTYPE;prior public.pilot_events%ROWTYPE;
 h text;outcome jsonb;incident public.pilot_events%ROWTYPE;subject text;eid uuid;stamp timestamptz;samples jsonb;
BEGIN
 SELECT principal_id INTO actor FROM public.case_principals p WHERE p.credential_sha256=credential
  AND p.role='OPS_ADMIN' AND NOT p.revoked AND p.expires_at>clock_timestamp() FOR SHARE;
 IF actor IS NULL THEN RETURN '{"error":"FORBIDDEN"}';END IF;
 PERFORM 1 FROM public.backend_actor_grants WHERE principal_id=actor AND scope=CASE WHEN action IN ('STATUS','SUMMARY') THEN 'OPS_READ' ELSE 'RELEASE_ADMIN' END FOR SHARE;
 IF NOT FOUND THEN RETURN '{"error":"FORBIDDEN"}';END IF;
 IF action NOT IN ('STATUS','SUMMARY','CONTROL','INCIDENT') THEN RETURN '{"error":"INVALID"}';END IF;
 IF action IN ('CONTROL','INCIDENT') THEN
  IF p_key IS NULL THEN RETURN '{"error":"INVALID"}';END IF;
  PERFORM pg_advisory_xact_lock(1700120019);
  h:=encode(sha256(convert_to(action||params::text,'UTF8')),'hex');
  SELECT * INTO prior FROM public.pilot_events WHERE pilot_events.actor=pilot.actor AND key_hash=p_key;
  IF FOUND THEN IF prior.payload_hash<>h THEN RETURN '{"error":"CONFLICT"}';END IF;RETURN prior.receipt;END IF;
 END IF;
 IF action='CONTROL' THEN INSERT INTO public.pilot_state(singleton) VALUES(true) ON CONFLICT DO NOTHING;END IF;
 IF action IN ('CONTROL','INCIDENT') THEN SELECT * INTO s FROM public.pilot_state WHERE singleton FOR UPDATE;
 ELSE SELECT * INTO s FROM public.pilot_state WHERE singleton;END IF;
 IF s.pilot_id IS NULL AND action='INCIDENT' THEN RETURN '{"error":"CONFLICT"}';END IF;
 IF action='CONTROL' THEN
  IF (params->>'expected_epoch')::bigint IS DISTINCT FROM s.epoch THEN RETURN '{"error":"CONFLICT"}';END IF;
  IF params->>'action' NOT IN ('PAUSE','RESUME') OR params->>'reason_code' !~ '^[A-Z][A-Z0-9_]{0,63}$'
   OR (params->>'lease_seconds')::int NOT BETWEEN 1 AND 1800 THEN RETURN '{"error":"INVALID"}';END IF;
  UPDATE public.pilot_state SET epoch=epoch+1,state=CASE WHEN params->>'action'='RESUME' THEN 'RUNNING' ELSE 'PAUSED' END,
   reason_code=params->>'reason_code',valid_until=clock_timestamp()+make_interval(secs=>CASE WHEN params->>'action'='RESUME' THEN (params->>'lease_seconds')::int ELSE 0 END)
   WHERE singleton RETURNING * INTO s;
 ELSIF action='INCIDENT' THEN
  subject:=params->>'incident_id';
  IF subject IS NULL THEN
   IF params->>'state'<>'OPEN' OR (params->>'expected_revision')::int<>0 THEN RETURN '{"error":"CONFLICT"}';END IF;
   subject:=gen_random_uuid()::text;
  ELSE
   SELECT * INTO incident FROM public.pilot_events e WHERE e.subject=pilot.subject AND e.action='INCIDENT' ORDER BY sequence DESC LIMIT 1;
   IF NOT FOUND OR incident.revision<>(params->>'expected_revision')::int THEN RETURN '{"error":"CONFLICT"}';END IF;
   IF NOT coalesce(((incident.state='OPEN' AND params->>'state'='CONTAINED') OR (incident.state='CONTAINED' AND params->>'state'='RESOLVED' AND params->>'evidence_ref' ~ '^[a-f0-9]{64}$')),false) THEN RETURN '{"error":"CONFLICT"}';END IF;
  END IF;
 END IF;
 IF action='SUMMARY' THEN
  stamp:=date_trunc('hour',clock_timestamp())+floor(extract(minute from clock_timestamp())/5)*interval '5 minutes';
  SELECT coalesce(jsonb_agg(jsonb_build_object('status',status,'duration_ms',duration_ms,'stop_code',stop_code)),'[]') INTO samples
   FROM public.backend_request_traces WHERE created_at>=stamp-interval '5 minutes' AND created_at<stamp;
  RETURN jsonb_build_object('as_of',stamp,'from',stamp-interval '5 minutes','samples',samples);
 END IF;
 outcome:=jsonb_build_object('pilot_id',s.pilot_id,'epoch',coalesce(s.epoch,0),'state',CASE WHEN s.state='RUNNING' AND s.valid_until>clock_timestamp() THEN 'RUNNING' ELSE 'PAUSED' END,
  'valid_until',s.valid_until,'reason_code',s.reason_code,'ai_activation_allowed',false);
 IF action='INCIDENT' THEN outcome:=outcome||jsonb_build_object('incident_id',subject,'revision',coalesce(incident.revision,0)+1,'state',params->>'state');END IF;
 IF action IN ('CONTROL','INCIDENT') THEN
  INSERT INTO public.pilot_events(actor,action,subject,epoch,revision,state,reason_code,evidence_ref,next_block,key_hash,payload_hash,receipt)
   VALUES(actor,action,subject,s.epoch,coalesce(incident.revision,0)+1,params->>'state',params->>'reason_code',params->>'evidence_ref',params->>'next_block',p_key,h,outcome);
 END IF;
 RETURN outcome;
END $$;
REVOKE ALL ON FUNCTION eng01_pilot_admit(),eng01_pilot_guard(),eng01_pilot_operation(text,text,text,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_pilot_admit(),eng01_pilot_operation(text,text,text,jsonb) TO eng01_app;
GRANT EXECUTE ON FUNCTION eng01_pilot_admit() TO eng01_maintenance;

ALTER TABLE batch_rows ADD COLUMN pilot_epoch bigint;
CREATE FUNCTION eng01_pilot_batch_guard() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE e bigint;
BEGIN
 IF (NEW.status='RUNNING' AND NEW.lease_token IS DISTINCT FROM OLD.lease_token) OR (NEW.result IS NOT NULL AND NEW.result IS DISTINCT FROM OLD.result) THEN
  e:=public.eng01_pilot_admit();
  IF NEW.status='RUNNING' AND NEW.lease_token IS DISTINCT FROM OLD.lease_token THEN NEW.pilot_epoch:=e;
  ELSIF e IS NOT NULL AND OLD.pilot_epoch IS DISTINCT FROM e THEN RAISE EXCEPTION 'STALE_PILOT_EPOCH';END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER pilot_batch_row BEFORE UPDATE ON batch_rows FOR EACH ROW EXECUTE FUNCTION eng01_pilot_batch_guard();
REVOKE ALL ON FUNCTION eng01_pilot_batch_guard() FROM PUBLIC;

CREATE FUNCTION eng01_pilot_erasure_event() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE s public.pilot_state%ROWTYPE;subject_id text;kind text;
BEGIN
 SELECT * INTO s FROM public.pilot_state WHERE singleton FOR SHARE;
 IF NOT FOUND THEN IF TG_OP='DELETE' THEN RETURN OLD;END IF;RETURN NEW;END IF;
 IF TG_TABLE_NAME='analysis_requests' THEN
  subject_id:=encode(sha256(convert_to(OLD.request_id,'UTF8')),'hex');kind:='DELETE_CASE';
 ELSE
  IF NOT NEW.revoked OR OLD.revoked THEN RETURN NEW;END IF;
  subject_id:=OLD.principal_id::text;kind:='REVOKE_PRINCIPAL';
 END IF;
 INSERT INTO public.pilot_events(action,subject,epoch,reason_code) VALUES(kind,subject_id,s.epoch,'RETENTION_AUTHORITY');
 IF TG_OP='DELETE' THEN RETURN OLD;END IF;RETURN NEW;
END $$;
CREATE TRIGGER pilot_delete BEFORE DELETE ON analysis_requests FOR EACH ROW EXECUTE FUNCTION eng01_pilot_erasure_event();
CREATE TRIGGER pilot_revoke BEFORE UPDATE OF revoked ON case_principals FOR EACH ROW EXECUTE FUNCTION eng01_pilot_erasure_event();
REVOKE ALL ON FUNCTION eng01_pilot_erasure_event() FROM PUBLIC;

CREATE FUNCTION eng01_pilot_initialize() RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(1700120019);
 INSERT INTO public.pilot_state(singleton) VALUES(true) ON CONFLICT DO NOTHING;
 UPDATE public.pilot_state SET state='PAUSED',epoch=epoch+1,valid_until=clock_timestamp(),reason_code='PROCESS_START' WHERE singleton;
 RETURN true;
END $$;
REVOKE ALL ON FUNCTION eng01_pilot_initialize() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_pilot_initialize() TO eng01_app;

CREATE FUNCTION eng01_pilot_validate_claim(origin jsonb) RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE e bigint;claimed bigint;
BEGIN
 e:=public.eng01_pilot_admit();IF e IS NULL THEN RETURN true;END IF;
 SELECT pilot_epoch INTO claimed FROM public.batch_rows WHERE job_id=(origin->>'job_id')::uuid AND row_id=origin->>'row_id' AND lease_token=(origin->>'lease_token')::uuid AND lease_until>clock_timestamp() AND status='RUNNING' FOR SHARE;
 IF NOT FOUND OR claimed IS DISTINCT FROM e THEN RAISE EXCEPTION 'STALE_PILOT_CLAIM';END IF;
 RETURN true;
END $$;
REVOKE ALL ON FUNCTION eng01_pilot_validate_claim(jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_pilot_validate_claim(jsonb) TO eng01_app;

CREATE FUNCTION eng01_pilot_token_event() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE s public.pilot_state%ROWTYPE;
BEGIN
 SELECT * INTO s FROM public.pilot_state WHERE singleton FOR SHARE;
 IF FOUND AND (TG_OP='DELETE' OR NEW.token_sha256 IS DISTINCT FROM OLD.token_sha256) THEN
  INSERT INTO public.pilot_events(action,subject,epoch,reason_code) VALUES('REVOKE_TOKEN',OLD.token_sha256,s.epoch,'TOKEN_INVALIDATED');
 END IF;
 IF TG_OP='DELETE' THEN RETURN OLD;END IF;RETURN NEW;
END $$;
CREATE TRIGGER pilot_token BEFORE DELETE OR UPDATE OF token_sha256 ON case_verify_tokens FOR EACH ROW EXECUTE FUNCTION eng01_pilot_token_event();
REVOKE ALL ON FUNCTION eng01_pilot_token_event() FROM PUBLIC;
