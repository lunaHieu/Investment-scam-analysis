"""Privileged local bootstrap only. API never imports this module or admin env."""
from psycopg import sql
from sqlalchemy import text
from eng01.infrastructure.config import settings_for
from eng01.infrastructure.postgres import make_engine, APPLICATION_TABLES, OWNERSHIP_TABLES, PILOT_TABLES


def main():
    admin = settings_for("admin")
    if admin.db_name != "eng01_dev" or admin.db_host != "127.0.0.1" or admin.db_port != 55432:
        raise SystemExit("Provisioning is restricted to the isolated eng01_dev database on 127.0.0.1:55432.")
    engine = make_engine(admin)
    try:
        with engine.begin() as connection:
            if not connection.execute(text("SELECT rolsuper FROM pg_roles WHERE rolname=current_user")).scalar_one():
                raise ValueError("Administrator bootstrap role required")
            raw = connection.connection.driver_connection
            for purpose in ("migration", "runtime", "maintenance", "review"):
                cfg = settings_for(purpose)
                if not connection.execute(text("SELECT 1 FROM pg_roles WHERE rolname=:r"), {"r": cfg.db_user}).scalar():
                    connection.exec_driver_sql(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(cfg.db_user)).as_string(raw))
                connection.exec_driver_sql(sql.SQL("ALTER ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD {}").format(
                    sql.Identifier(cfg.db_user), sql.Literal(cfg.db_password.get_secret_value())).as_string(raw))
            connection.exec_driver_sql("CREATE EXTENSION IF NOT EXISTS vector")
            connection.exec_driver_sql("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
            connection.exec_driver_sql("ALTER SCHEMA public OWNER TO eng01_migrator")
            connection.exec_driver_sql("REVOKE CONNECT ON DATABASE eng01_dev FROM PUBLIC")
            connection.exec_driver_sql("REVOKE TEMPORARY ON DATABASE eng01_dev FROM PUBLIC")
            connection.exec_driver_sql("GRANT CONNECT ON DATABASE eng01_dev TO eng01_migrator,eng01_app,eng01_maintenance,eng01_reviewer")
            connection.exec_driver_sql("GRANT CREATE ON DATABASE eng01_dev TO eng01_migrator")
            connection.exec_driver_sql("GRANT USAGE ON SCHEMA public TO eng01_app,eng01_maintenance,eng01_reviewer")
            names = set(APPLICATION_TABLES | PILOT_TABLES | OWNERSHIP_TABLES) | {"alembic_version", "analysis_sources", "knowledge_releases", "knowledge_active_release", "knowledge_release_events"}
            existing = connection.execute(text("SELECT tablename FROM pg_tables WHERE schemaname='public'")).scalars()
            for name in existing:
                if name in names:
                    connection.exec_driver_sql(sql.SQL("ALTER TABLE public.{} OWNER TO eng01_migrator").format(sql.Identifier(name)).as_string(raw))
            functions = connection.execute(text("SELECT p.oid::regprocedure::text FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='public' AND p.proname LIKE 'eng01_%'")).scalars().all()
            for function in functions:
                # regprocedure comes from PostgreSQL catalog, not user input.
                connection.exec_driver_sql("ALTER FUNCTION " + function + " OWNER TO eng01_migrator")
        print("Local DB roles provisioned; only migrator owns project schema/objects.")
    except Exception:
        raise SystemExit("DB provisioning failed; credentials redacted. Verify local administrator connection.") from None
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
