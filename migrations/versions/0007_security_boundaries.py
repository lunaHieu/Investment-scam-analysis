"""Protect trigger name resolution and remove runtime temporary-schema privileges."""
from alembic import op

revision='0007_security_boundaries'
down_revision='0006_context_snapshot'
branch_labels=None
depends_on=None


def upgrade():
    op.execute("""DO $$ DECLARE fn TEXT; BEGIN
       EXECUTE format('REVOKE TEMPORARY ON DATABASE %I FROM PUBLIC',current_database());
       FOR fn IN SELECT p.oid::regprocedure::TEXT FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
          WHERE n.nspname='public' AND p.proname LIKE 'eng01_%' LOOP
          EXECUTE 'ALTER FUNCTION '||fn||' SET search_path TO pg_catalog, public, pg_temp';
       END LOOP;
    END $$""")


def downgrade():
    raise RuntimeError('Do not silently restore runtime schema-shadowing privileges.')
