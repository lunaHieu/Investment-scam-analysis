-- @statement

CREATE OR REPLACE FUNCTION eng01_publish_knowledge(version TEXT, reviewer TEXT, expected_sha TEXT) RETURNS TEXT
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
DECLARE release public.knowledge_releases%ROWTYPE; previous TEXT; actual TEXT;
BEGIN
 PERFORM pg_advisory_xact_lock(1700120001);
 SELECT * INTO release FROM public.knowledge_releases WHERE kb_version=version FOR UPDATE;
 IF NOT FOUND OR release.status<>'DRAFT' OR length(trim(reviewer))=0 OR reviewer=release.prepared_by THEN
   RAISE EXCEPTION 'Independent review of a draft release required' USING ERRCODE='23514';
 END IF;
 actual=public.eng01_release_digest(version);
 IF expected_sha IS DISTINCT FROM actual THEN RAISE EXCEPTION 'Manifest differs from reviewed content' USING ERRCODE='23514'; END IF;
 SELECT kb_version INTO previous FROM public.knowledge_active_release WHERE singleton FOR UPDATE;
 UPDATE public.knowledge_base SET is_active=TRUE WHERE kb_version=version;
 UPDATE public.question_bank SET is_active=TRUE WHERE kb_version=version;
 UPDATE public.knowledge_releases SET status='PUBLISHED',manifest_sha256=actual,approved_by=reviewer,approved_at=clock_timestamp() WHERE kb_version=version;
 INSERT INTO public.knowledge_active_release(singleton,kb_version) VALUES(TRUE,version)
  ON CONFLICT(singleton) DO UPDATE SET kb_version=EXCLUDED.kb_version,changed_at=clock_timestamp();
 INSERT INTO public.knowledge_release_events(action,previous_version,target_version,actor_id,database_actor,manifest_sha256)
  VALUES('PUBLISH',previous,version,reviewer,session_user,actual);
 RETURN actual;
END $$;

-- @statement

CREATE OR REPLACE FUNCTION eng01_rollback_knowledge(version TEXT, reviewer TEXT, expected_sha TEXT) RETURNS TEXT
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
DECLARE release public.knowledge_releases%ROWTYPE; previous TEXT;
BEGIN
 PERFORM pg_advisory_xact_lock(1700120001);
 SELECT * INTO release FROM public.knowledge_releases WHERE kb_version=version FOR SHARE;
 IF NOT FOUND OR release.status<>'PUBLISHED' OR release.manifest_sha256 IS DISTINCT FROM expected_sha OR length(trim(reviewer))=0 THEN
   RAISE EXCEPTION 'Rollback requires a previously approved release and checksum' USING ERRCODE='23514';
 END IF;
 SELECT kb_version INTO previous FROM public.knowledge_active_release WHERE singleton FOR UPDATE;
 INSERT INTO public.knowledge_active_release(singleton,kb_version) VALUES(TRUE,version)
  ON CONFLICT(singleton) DO UPDATE SET kb_version=EXCLUDED.kb_version,changed_at=clock_timestamp();
 INSERT INTO public.knowledge_release_events(action,previous_version,target_version,actor_id,database_actor,manifest_sha256)
  VALUES('ROLLBACK',previous,version,reviewer,session_user,expected_sha);
 RETURN version;
END $$;
