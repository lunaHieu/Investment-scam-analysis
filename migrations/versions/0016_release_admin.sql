CREATE TABLE backend_actor_grants(
 principal_id UUID NOT NULL REFERENCES case_principals,scope TEXT NOT NULL CHECK(scope IN ('KN_PREPARE','KN_REVIEW','RELEASE_ADMIN','OPS_READ')),
 PRIMARY KEY(principal_id,scope));
CREATE TABLE product_releases(
 release_id TEXT PRIMARY KEY CHECK(length(release_id) BETWEEN 1 AND 160),manifest JSONB NOT NULL,
 digest TEXT NOT NULL CHECK(digest ~ '^[a-f0-9]{64}$'),revision INTEGER NOT NULL DEFAULT 1 CHECK(revision>0),
 state TEXT NOT NULL CHECK(state IN ('DRAFT','PENDING_REVIEW','APPROVED','PUBLISHED','REJECTED','REVOKED')),
 prepared_by UUID NOT NULL REFERENCES case_principals,reviewed_by UUID REFERENCES case_principals,
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),CHECK(reviewed_by IS NULL OR prepared_by<>reviewed_by));
CREATE INDEX product_release_preparer ON product_releases(prepared_by);
CREATE TABLE backend_release_audit(
 event_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,kind TEXT NOT NULL,subject_id TEXT NOT NULL,
 action TEXT NOT NULL,actor UUID NOT NULL REFERENCES case_principals,revision INTEGER NOT NULL,digest TEXT NOT NULL,
 reason_code TEXT NOT NULL CHECK(reason_code ~ '^[A-Z0-9_]{1,64}$'),created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp());
CREATE INDEX backend_release_audit_time ON backend_release_audit(created_at);
ALTER TABLE knowledge_releases ADD COLUMN backend_state TEXT NOT NULL DEFAULT 'LEGACY'
 CHECK(backend_state IN ('LEGACY','DRAFT','PENDING_REVIEW','APPROVED','PUBLISHED','REJECTED','REVOKED')),
 ADD COLUMN backend_revision INTEGER NOT NULL DEFAULT 0,ADD COLUMN backend_digest TEXT,
 ADD COLUMN prepared_principal UUID REFERENCES case_principals,ADD COLUMN reviewed_principal UUID REFERENCES case_principals,
 ADD COLUMN rights_until TIMESTAMPTZ;
CREATE OR REPLACE FUNCTION eng01_guard_release() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF OLD.status='PUBLISHED' THEN
  IF TG_OP='UPDATE' AND (to_jsonb(NEW)-ARRAY['backend_state','backend_revision','reviewed_principal'])=
    (to_jsonb(OLD)-ARRAY['backend_state','backend_revision','reviewed_principal']) THEN RETURN NEW;END IF;
  RAISE EXCEPTION 'Published release metadata is immutable' USING ERRCODE='55000';
 END IF;
 IF TG_OP='DELETE' THEN RETURN OLD;END IF;RETURN NEW;
END $$;
CREATE OR REPLACE FUNCTION eng01_guard_knowledge_content() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE release public.knowledge_releases%ROWTYPE;
BEGIN
 SELECT * INTO release FROM public.knowledge_releases WHERE kb_version=COALESCE(NEW.kb_version,OLD.kb_version) FOR SHARE;
 IF NOT FOUND THEN RAISE EXCEPTION 'Knowledge release missing' USING ERRCODE='55000';END IF;
 IF release.status<>'DRAFT' THEN
  IF TG_OP='UPDATE' AND OLD.is_active AND NOT NEW.is_active
    AND to_jsonb(NEW)-ARRAY['is_active','tsv']=to_jsonb(OLD)-ARRAY['is_active','tsv'] THEN RETURN NEW;END IF;
  RAISE EXCEPTION 'Published knowledge is immutable' USING ERRCODE='55000';
 END IF;
 IF TG_OP='DELETE' THEN RETURN OLD;END IF;
 IF TG_TABLE_NAME='knowledge_base' THEN
  IF NEW.content_sha256<>encode(sha256(convert_to(NEW.content,'UTF8')),'hex') THEN RAISE EXCEPTION 'Knowledge checksum mismatch' USING ERRCODE='23514';END IF;
  IF NEW.embedding IS NOT NULL AND (NEW.embedding_model,NEW.embedding_dimensions,NEW.embedding_version)
    IS DISTINCT FROM (release.embedding_model,release.embedding_dimensions,release.embedding_version) THEN RAISE EXCEPTION 'Embedding profile differs' USING ERRCODE='23514';END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TABLE backend_case_bindings(request_id TEXT PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,binding JSONB NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp());
CREATE INDEX backend_case_bindings_time ON backend_case_bindings(created_at);
REVOKE ALL ON backend_case_bindings FROM PUBLIC,eng01_app;

CREATE FUNCTION eng01_backend_actor(credential TEXT,required_scope TEXT) RETURNS UUID
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor public.case_principals%ROWTYPE;
BEGIN
 SELECT * INTO actor FROM public.case_principals p WHERE p.credential_sha256=credential AND NOT p.revoked
 AND p.expires_at>clock_timestamp() FOR SHARE;
 IF NOT FOUND THEN RETURN NULL;END IF;
 IF required_scope='OWNER' AND actor.role='OWNER' THEN RETURN actor.principal_id;END IF;
 IF actor.role='OPS_ADMIN' THEN
  PERFORM 1 FROM public.backend_actor_grants g WHERE g.principal_id=actor.principal_id AND g.scope=required_scope FOR SHARE;
  IF FOUND THEN RETURN actor.principal_id;END IF;
 END IF;
 RETURN NULL;
END $$;

CREATE FUNCTION eng01_runtime_pin(credential TEXT,request TEXT,binding JSONB,write_pin BOOLEAN) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE actor UUID;prior JSONB;
BEGIN
 actor:=public.eng01_core_owner(credential,request);
 IF actor IS NULL THEN RETURN '{"error":"NOT_FOUND"}';END IF;
 IF write_pin THEN INSERT INTO public.backend_case_bindings(request_id,binding) VALUES(request,binding) ON CONFLICT DO NOTHING;END IF;
 SELECT b.binding INTO prior FROM public.backend_case_bindings b WHERE b.request_id=request FOR SHARE;
 IF write_pin AND prior IS NOT NULL AND prior<>binding THEN RETURN '{"error":"CONFLICT"}';END IF;
 RETURN jsonb_build_object('binding',coalesce(prior,binding));
END $$;

CREATE FUNCTION eng01_backend_release(credential TEXT,action TEXT,kind TEXT,subject TEXT,payload JSONB) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
<<governance>>
DECLARE actor UUID;required_scope TEXT;state TEXT;rev INTEGER;digest TEXT;preparer UUID;reviewer UUID;actual TEXT;
 doc JSONB;entry JSONB;kb public.knowledge_releases%ROWTYPE;prd public.product_releases%ROWTYPE;
BEGIN
 IF kind NOT IN ('KN','PRODUCT') OR action NOT IN ('CREATE','EDIT','READ','SUBMIT','APPROVE','REJECT','PUBLISH','REVOKE','ROLLBACK') THEN RETURN '{"error":"INVALID"}';END IF;
 required_scope:=CASE WHEN kind='PRODUCT' THEN 'RELEASE_ADMIN' WHEN action IN ('CREATE','EDIT','SUBMIT') THEN 'KN_PREPARE' ELSE 'KN_REVIEW' END;
 actor:=public.eng01_backend_actor(credential,required_scope);
 IF actor IS NULL THEN
   IF EXISTS(SELECT 1 FROM public.case_principals WHERE credential_sha256=credential AND NOT revoked AND expires_at>clock_timestamp())
   THEN RETURN '{"error":"FORBIDDEN"}';END IF;
   RETURN '{"error":"UNAUTHENTICATED"}';
 END IF;
 PERFORM pg_advisory_xact_lock(1700120001);
 IF kind='KN' THEN
  SELECT * INTO kb FROM public.knowledge_releases WHERE kb_version=subject FOR UPDATE;
  state:=kb.backend_state;rev:=kb.backend_revision;digest:=kb.backend_digest;preparer:=kb.prepared_principal;reviewer:=kb.reviewed_principal;
 ELSE
  SELECT * INTO prd FROM public.product_releases WHERE release_id=subject FOR UPDATE;
  state:=prd.state;rev:=prd.revision;digest:=prd.digest;preparer:=prd.prepared_by;reviewer:=prd.reviewed_by;
 END IF;
 IF action='READ' THEN
  IF state IS NULL OR state='LEGACY' THEN RETURN '{"error":"NOT_FOUND"}';END IF;
  RETURN jsonb_build_object('subject_id',subject,'state',state,'revision',rev,'digest',digest,'document',CASE WHEN kind='PRODUCT' THEN prd.manifest ELSE NULL END);
 END IF;
 IF action='CREATE' THEN
  IF state IS NOT NULL THEN RETURN '{"error":"CONFLICT"}';END IF;
  IF coalesce((payload->>'expected_revision')::int,-1)<>0 THEN RETURN '{"error":"CONFLICT"}';END IF;
 ELSE
  IF state IS NULL OR state='LEGACY' THEN RETURN '{"error":"NOT_FOUND"}';END IF;
  IF (payload->>'expected_revision')::int IS DISTINCT FROM rev OR payload->>'expected_digest' IS DISTINCT FROM digest THEN RETURN '{"error":"CONFLICT"}';END IF;
  IF kind='KN' AND public.eng01_release_digest(subject) IS DISTINCT FROM digest THEN RETURN '{"error":"CONFLICT"}';END IF;
 END IF;
 IF payload->>'reason_code' IS NULL OR payload->>'reason_code' !~ '^[A-Z0-9_]{1,64}$' THEN RETURN '{"error":"INVALID"}';END IF;
 IF action IN ('CREATE','EDIT') THEN
  IF action='EDIT' AND (state NOT IN ('DRAFT','PENDING_REVIEW','APPROVED','REJECTED') OR preparer<>actor) THEN RETURN '{"error":"FORBIDDEN"}';END IF;
  doc:=payload->'document';
  IF jsonb_typeof(doc) IS DISTINCT FROM 'object' OR octet_length(doc::text)>1000000 THEN RETURN '{"error":"INVALID"}';END IF;
  digest:=encode(sha256(convert_to(doc::text,'UTF8')),'hex');
  IF kind='PRODUCT' THEN
   IF doc->>'scope' IS DISTINCT FROM 'SOFTWARE_INTERNAL' OR doc->>'release_id' IS DISTINCT FROM subject
    OR coalesce(jsonb_array_length(doc->'approvals'),0)<>0 OR doc->>'activation_record_id' IS NOT NULL THEN RETURN '{"error":"INVALID"}';END IF;
   INSERT INTO public.product_releases(release_id,manifest,digest,state,prepared_by) VALUES(subject,doc,digest,'DRAFT',actor)
   ON CONFLICT(release_id) DO UPDATE SET manifest=doc,digest=EXCLUDED.digest,state='DRAFT',reviewed_by=NULL,revision=product_releases.revision+1;
  ELSE
   IF doc->>'rights_until' IS NULL OR (doc->>'rights_until')::timestamptz<=clock_timestamp() OR jsonb_typeof(doc->'documents') IS DISTINCT FROM 'array'
    OR jsonb_array_length(doc->'documents') NOT BETWEEN 1 AND 100 THEN RETURN '{"error":"INVALID"}';END IF;
   INSERT INTO public.knowledge_releases(kb_version,prepared_by,prepared_principal,backend_state,backend_revision,rights_until)
    VALUES(subject,actor::text,actor,'DRAFT',1,(doc->>'rights_until')::timestamptz)
   ON CONFLICT(kb_version) DO UPDATE SET backend_state='DRAFT',backend_revision=knowledge_releases.backend_revision+1,reviewed_principal=NULL,rights_until=(doc->>'rights_until')::timestamptz;
   DELETE FROM public.knowledge_base WHERE kb_version=subject;
   FOR entry IN SELECT * FROM jsonb_array_elements(doc->'documents') LOOP
    INSERT INTO public.knowledge_base(kb_id,source_id,title,content,kb_version,source_url,source_locator,rights_record,retrieved_at,content_sha256)
    VALUES(gen_random_uuid()::text,entry->>'source_id',entry->>'title',entry->>'text',subject,entry->>'source_url',entry->>'source_locator',entry->>'rights_record',clock_timestamp(),entry->>'text_sha256');
   END LOOP;
   digest:=public.eng01_release_digest(subject);
   UPDATE public.knowledge_releases SET backend_digest=digest WHERE kb_version=subject;
  END IF;
  state:='DRAFT';rev:=coalesce(rev,0)+1;
 ELSE
  IF kind='KN' AND kb.rights_until<=clock_timestamp() AND action<>'REVOKE' THEN RETURN '{"error":"RIGHTS_EXPIRED"}';END IF;
  IF action='SUBMIT' AND state='DRAFT' AND actor=preparer THEN state:='PENDING_REVIEW';
  ELSIF action IN ('APPROVE','REJECT') AND state='PENDING_REVIEW' AND actor<>preparer THEN state:=CASE action WHEN 'APPROVE' THEN 'APPROVED' ELSE 'REJECTED' END;reviewer:=actor;
  ELSIF action='PUBLISH' AND state='APPROVED' AND actor=reviewer THEN
   IF kind='KN' THEN PERFORM public.eng01_publish_knowledge(subject,actor::text,digest);END IF;state:='PUBLISHED';
  ELSIF action='REVOKE' AND state IN ('APPROVED','PUBLISHED') THEN
   state:='REVOKED';
   IF kind='KN' THEN
    UPDATE public.knowledge_base SET is_active=false WHERE kb_version=subject;
    UPDATE public.question_bank SET is_active=false WHERE kb_version=subject;
    DELETE FROM public.knowledge_active_release WHERE kb_version=subject;
   END IF;
  ELSIF action='ROLLBACK' AND state='PUBLISHED' THEN
   IF kind='KN' THEN PERFORM public.eng01_rollback_knowledge(subject,actor::text,digest);END IF;
  ELSE RETURN '{"error":"FORBIDDEN"}';END IF;
  rev:=rev+1;
  IF kind='PRODUCT' THEN UPDATE public.product_releases SET state=governance.state,revision=rev,reviewed_by=reviewer WHERE release_id=subject;
  ELSE UPDATE public.knowledge_releases SET backend_state=state,backend_revision=rev,reviewed_principal=reviewer WHERE kb_version=subject;END IF;
 END IF;
 INSERT INTO public.backend_release_audit(kind,subject_id,action,actor,revision,digest,reason_code)
 VALUES(kind,subject,action,actor,rev,digest,payload->>'reason_code');
 RETURN jsonb_build_object('subject_id',subject,'state',state,'revision',rev,'digest',digest);
END $$;
REVOKE ALL ON backend_actor_grants,product_releases,backend_release_audit FROM PUBLIC,eng01_app;
REVOKE ALL ON FUNCTION eng01_backend_actor(text,text) FROM PUBLIC;
REVOKE ALL ON FUNCTION eng01_backend_release(text,text,text,text,jsonb),eng01_runtime_pin(text,text,jsonb,boolean) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_backend_release(text,text,text,text,jsonb),eng01_runtime_pin(text,text,jsonb,boolean) TO eng01_app;

CREATE FUNCTION eng01_runtime_release(subject TEXT,expected TEXT) RETURNS JSONB
LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
 SELECT manifest FROM public.product_releases WHERE release_id=subject AND state='PUBLISHED' AND digest=expected
 AND digest=encode(sha256(convert_to(manifest::text,'UTF8')),'hex')
$$;
CREATE FUNCTION eng01_knowledge_ticket(subject TEXT) RETURNS JSONB
LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
 SELECT CASE WHEN EXISTS(SELECT 1 FROM public.knowledge_releases WHERE kb_version=subject AND backend_state<>'LEGACY') THEN (
 SELECT jsonb_build_object('release',r.kb_version,'revision',r.backend_revision,'digest',r.backend_digest,'rights_until',r.rights_until,
 'documents',(SELECT jsonb_agg(jsonb_build_object('id',b.source_id,'text',b.content) ORDER BY b.source_id,b.kb_id) FROM public.knowledge_base b WHERE b.kb_version=r.kb_version))
 FROM public.knowledge_releases r JOIN public.knowledge_active_release a USING(kb_version)
 WHERE r.kb_version=subject AND r.backend_state='PUBLISHED' AND r.status='PUBLISHED' AND r.rights_until>clock_timestamp()
 AND r.backend_digest=public.eng01_release_digest(subject)) ELSE jsonb_build_object('policy','UNMANAGED','release',subject) END
$$;
REVOKE ALL ON FUNCTION eng01_runtime_release(text,text),eng01_knowledge_ticket(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_runtime_release(text,text),eng01_knowledge_ticket(text) TO eng01_app;

CREATE FUNCTION eng01_runtime_core_commit(credential TEXT,request TEXT,p_key TEXT,p_hash TEXT,p_expected INTEGER,p_snapshot JSONB,p_receipt JSONB,p_binding JSONB) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE pin JSONB;target JSONB;release public.knowledge_releases%ROWTYPE;outcome JSONB;
BEGIN
 pin:=public.eng01_runtime_pin(credential,request,p_binding,true);
 IF pin ? 'error' THEN RETURN pin;END IF;
 PERFORM pg_advisory_xact_lock(hashtextextended('agent:'||request,0));
 IF p_binding->>'managed_knowledge'='true' THEN
  PERFORM pg_advisory_xact_lock_shared(1700120001);
  FOR target IN SELECT * FROM jsonb_array_elements(p_receipt#>'{result,targets}') LOOP
   IF target#>>'{reference_context,status}' IN ('FOUND','PARTIAL') THEN
    SELECT * INTO release FROM public.knowledge_releases WHERE kb_version=target#>>'{reference_context,release}' FOR SHARE;
    IF coalesce(p_binding->>'allow_unmanaged_knowledge','false')='true' AND (NOT FOUND OR release.backend_state='LEGACY') THEN CONTINUE;END IF;
    IF NOT FOUND OR release.backend_state<>'PUBLISHED' OR release.rights_until<=clock_timestamp()
      OR release.backend_digest<>public.eng01_release_digest(release.kb_version) THEN RETURN '{"error":"CONFLICT"}';END IF;
   END IF;
  END LOOP;
 END IF;
 outcome:=public.eng01_core_commit(credential,request,p_key,p_hash,p_expected,p_snapshot,p_receipt);
 IF p_binding->>'managed_knowledge'='true' THEN
  FOR target IN SELECT * FROM jsonb_array_elements(p_receipt#>'{result,targets}') LOOP
   IF target#>>'{reference_context,status}' IN ('FOUND','PARTIAL') AND
    NOT(coalesce(p_binding->>'allow_unmanaged_knowledge','false')='true' AND NOT EXISTS(SELECT 1 FROM public.knowledge_releases WHERE kb_version=target#>>'{reference_context,release}' AND backend_state<>'LEGACY')) AND NOT EXISTS(
    SELECT 1 FROM public.knowledge_releases WHERE kb_version=target#>>'{reference_context,release}' AND backend_state='PUBLISHED' AND rights_until>clock_timestamp())
   THEN RAISE EXCEPTION 'Reference rights expired before commit' USING ERRCODE='40001';END IF;
  END LOOP;
 END IF;
 RETURN outcome;
END $$;
REVOKE ALL ON FUNCTION eng01_runtime_core_commit(text,text,text,text,integer,jsonb,jsonb,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_runtime_core_commit(text,text,text,text,integer,jsonb,jsonb,jsonb) TO eng01_app;
