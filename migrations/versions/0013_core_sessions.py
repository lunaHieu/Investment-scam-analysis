"""Opt-in CORE checkpoints; no legacy schema/policy mutation."""
from pathlib import Path
from alembic import op

revision = "0013_core_sessions"
down_revision = "0012_case_assessments"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(Path(__file__).with_suffix(".sql").read_text(encoding="utf8"))


def downgrade():
    op.execute("""
        DROP FUNCTION eng01_core_purge_expired(INTEGER);
        DROP FUNCTION eng01_core_commit(TEXT,TEXT,TEXT,TEXT,INTEGER,JSONB,JSONB);
        DROP FUNCTION eng01_core_read(TEXT,TEXT,TEXT);
        DROP FUNCTION eng01_core_owner(TEXT,TEXT);
        DROP TABLE core_commands;
        DROP TABLE core_sessions;
    """)
