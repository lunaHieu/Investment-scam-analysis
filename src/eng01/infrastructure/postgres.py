"""Readiness checks do not create tables or alter existing databases."""

from sqlalchemy import create_engine, text

from eng01.infrastructure.config import Settings

APPLICATION_TABLES = frozenset({
    "analysis_requests", "extracted_features", "model_predictions", "p1_assessments",
    "verification_sessions", "verification_turns", "p2_shadow_assessments",
    "knowledge_base", "question_bank", "kb_candidates", "audit_and_integration_logs",
    "analysis_sources", "knowledge_releases", "knowledge_active_release", "knowledge_release_events",
})
SCHEMA_REVISION = "0007_security_boundaries"


def make_engine(settings: Settings):
    return create_engine(settings.database_url(), pool_pre_ping=True, hide_parameters=True,
                         connect_args={"connect_timeout": settings.db_connect_timeout})


def check_database(settings: Settings) -> dict:
    engine = None
    try:
        engine = make_engine(settings)
        with engine.connect() as connection:
            version_num = int(connection.execute(text("SHOW server_version_num")).scalar_one())
            vector = connection.execute(text("SELECT extversion FROM pg_extension WHERE extname='vector'")).scalar_one_or_none()
            tables = set(connection.execute(text(
                "SELECT table_name FROM information_schema.tables WHERE table_schema='public'"
            )).scalars())
            revision = connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one_or_none() if "alembic_version" in tables else None
            role = dict(connection.execute(text("SELECT current_user AS name,rolsuper,rolcreatedb,rolcreaterole,rolbypassrls FROM pg_roles WHERE rolname=current_user")).mappings().one())
        missing = sorted(APPLICATION_TABLES - tables)
        safe_role = not any(role[k] for k in ("rolsuper", "rolcreatedb", "rolcreaterole", "rolbypassrls"))
        ready = version_num >= 150000 and bool(vector) and not missing and revision == SCHEMA_REVISION and safe_role
        return {"ready": ready, "server_version_num": version_num, "pgvector_version": vector,
                "schema_revision": revision, "missing_tables": missing, "role": role["name"], "role_safe": safe_role,
                "reason": "READY" if ready else "VERSION_EXTENSION_OR_MIGRATION_REQUIRED"}
    except Exception:
        # Driver messages can contain connection details. Publish only a fixed reason.
        return {"ready": False, "reason": "DATABASE_UNAVAILABLE_OR_UNCONFIGURED"}
    finally:
        if engine is not None:
            engine.dispose()
