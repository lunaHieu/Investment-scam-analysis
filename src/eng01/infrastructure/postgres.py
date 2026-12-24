"""Readiness checks do not create tables or alter existing databases."""

from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool

from eng01.infrastructure.config import PROJECT_ROOT, Settings
from .knowledge_preview import FusionKnowledgeRetriever
from .verification_pilot import PilotVerificationStore
from .fin_url_extractor import FinUrlExtractor
from .core_session_store import PostgresCoreSessionStore
from .runtime_registry import build_capabilities
from .runtime_binding import ReleaseBoundCoreStore
from .release_admin_store import PostgresReleaseAdminStore
from .batch_store import PostgresBatchStore
from .operation_store import PostgresOperationStore

APPLICATION_TABLES = frozenset({
    "analysis_requests", "extracted_features", "model_predictions", "p1_assessments",
    "verification_sessions", "verification_turns", "p2_shadow_assessments",
    "knowledge_base", "question_bank", "kb_candidates", "audit_and_integration_logs",
    "analysis_sources", "knowledge_releases", "knowledge_active_release", "knowledge_release_events",
})

SCHEMA_REVISION = "0012_case_assessments"
CORE_SCHEMA_REVISION = "0013_core_sessions"
LLM_SCHEMA_REVISION = "0014_llm_generation"
LLM_REPLAY_SCHEMA_REVISION = '0015_llm_attempt_lookup'
BACKEND_SCHEMA_REVISION='0016_release_admin'
LLM_TABLES = frozenset({"llm_generation_budget", "llm_generation_attempts"})
CORE_TABLES = frozenset({"core_sessions", "core_commands"})
PILOT_TABLES = frozenset({"agent_verification_cases", "agent_verification_sessions",
                          "agent_verification_events", "agent_context_snapshots"})
OWNERSHIP_TABLES = frozenset({"case_principals", "case_owners", "case_verify_tokens", "case_access_audit",
                              "case_reviewers", "case_feedback", "case_assessments"})


def make_core_session_store(settings: Settings):
    return PostgresCoreSessionStore(lambda: make_engine(settings))


def make_verification_store(settings: Settings):
    # Resolve credentials lazily so an unavailable database does not prevent startup.
    return PilotVerificationStore(lambda: make_engine(settings))


def make_engine(settings: Settings):
    # Factories are lazy and may outlive a short-lived app without a lifespan exit.
    # Never retain one idle pool per store/application instance.
    return create_engine(settings.database_url(), poolclass=NullPool, pool_pre_ping=True, hide_parameters=True,
                         connect_args={"connect_timeout": settings.db_connect_timeout})


def make_knowledge_retriever(settings: Settings):
    def query(statement, documents, queries):
        engine = make_engine(settings)
        try:
            with engine.begin() as connection:
                connection.exec_driver_sql("SET LOCAL statement_timeout = '5s'")
                return connection.execute(text(statement), {"documents": documents, "queries": queries}).scalar_one()
        finally:
            engine.dispose()

    return FusionKnowledgeRetriever(PROJECT_ROOT / "data/reference/kn_uts_vlc_v1", query)


def check_database(settings: Settings) -> dict:
    engine = None
    try:
        engine = make_engine(settings)
        with engine.connect() as connection:
            version_num = int(connection.execute(text("SHOW server_version_num")).scalar_one())
            vector = connection.execute(text("SELECT extversion FROM pg_extension WHERE extname='vector'")).scalar_one_or_none()
            tables = set(connection.execute(text(
                "SELECT c.relname FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='public' AND c.relkind IN ('r','p')"
            )).scalars())
            revision = connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one_or_none() if "alembic_version" in tables else None
            role = dict(connection.execute(text("SELECT current_user AS name,rolsuper,rolcreatedb,rolcreaterole,rolbypassrls FROM pg_roles WHERE rolname=current_user")).mappings().one())
            lookup_ready=bool(connection.execute(text("SELECT to_regprocedure('public.eng01_llm_lookup(text,text,jsonb,text,text,text)') IS NOT NULL")).scalar_one()) if settings.llm_explanations else True
            functions=[]
            if settings.core_sessions:functions+=['eng01_runtime_pin(text,text,jsonb,boolean)','eng01_runtime_core_commit(text,text,text,text,integer,jsonb,jsonb,jsonb)']
            if getattr(settings,'backend_admin_enabled',False):functions+=['eng01_backend_release(text,text,text,text,jsonb)','eng01_runtime_release(text,text)','eng01_knowledge_ticket(text)','eng01_operations(text,jsonb)']
            if getattr(settings,'batch_enabled',False):functions+=['eng01_batch_create(text,text,text,jsonb,jsonb)','eng01_batch_claim()','eng01_backend_purge(integer)',
                'eng01_batch_assessment(text,text,text,text,text,text,integer,text,jsonb,jsonb,jsonb,jsonb)']
            for signature in functions:
                lookup_ready=bool(connection.execute(text('SELECT to_regprocedure(:sig) IS NOT NULL'),{'sig':'public.'+signature}).scalar_one()) and lookup_ready
        required = APPLICATION_TABLES | PILOT_TABLES | OWNERSHIP_TABLES
        if settings.core_sessions:
            required = required | CORE_TABLES
        revisions = (CORE_SCHEMA_REVISION, LLM_SCHEMA_REVISION, LLM_REPLAY_SCHEMA_REVISION) if settings.core_sessions else (SCHEMA_REVISION, CORE_SCHEMA_REVISION, LLM_SCHEMA_REVISION, LLM_REPLAY_SCHEMA_REVISION)
        if settings.llm_explanations:
            required = required | LLM_TABLES
            revisions = (LLM_REPLAY_SCHEMA_REVISION,)
        revisions=(*revisions,BACKEND_SCHEMA_REVISION,'0017_batch_operations','0018_admin_workbench','0019_internal_pilot')
        if settings.core_sessions:
            required=required|{'backend_case_bindings'}
            if revision not in (BACKEND_SCHEMA_REVISION,'0017_batch_operations','0018_admin_workbench','0019_internal_pilot'):lookup_ready=False
        if getattr(settings,'backend_admin_enabled',False):
            required=required|{'backend_actor_grants','product_releases','backend_release_audit','backend_case_bindings'}
            if revision not in (BACKEND_SCHEMA_REVISION,'0017_batch_operations','0018_admin_workbench','0019_internal_pilot'):lookup_ready=False
        if getattr(settings,'batch_enabled',False):
            required=required|{'batch_jobs','batch_rows','backend_request_traces'}
            if revision not in ('0017_batch_operations','0018_admin_workbench','0019_internal_pilot'):lookup_ready=False
        missing = sorted(required - tables)
        safe_role = not any(role[k] for k in ("rolsuper", "rolcreatedb", "rolcreaterole", "rolbypassrls"))
        ready = version_num >= 150000 and bool(vector) and not missing and revision in revisions and safe_role and lookup_ready
        return {"ready": ready, "server_version_num": version_num, "pgvector_version": vector,
                "schema_revision": revision, "missing_tables": missing, "role": role["name"], "role_safe": safe_role,
                "reason": "READY" if ready else "VERSION_EXTENSION_OR_MIGRATION_REQUIRED"}
    except Exception:
        # Driver messages can contain connection details. Publish only a fixed reason.
        return {"ready": False, "reason": "DATABASE_UNAVAILABLE_OR_UNCONFIGURED"}
    finally:
        if engine is not None:
            engine.dispose()


def make_rule_extractor():
    return FinUrlExtractor()

from .admin_workbench_store import PostgresAdminWorkbenchStore

from .pilot_operations_store import PostgresPilotOperationsStore


def make_ml_port(settings: Settings):
    from .ml_inference import make_core_target_ml_port
    return make_core_target_ml_port(settings.ml_bundle_dir)
