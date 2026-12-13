"""Freeze offered questions per session; do not rewrite applied migration 0002."""
from pathlib import Path
from alembic import op

revision = "0003_verification_pinning"
down_revision = "0002_db_integrity"
branch_labels = None
depends_on = None


def upgrade():
    for statement in Path(__file__).with_suffix('.sql').read_text(encoding='utf-8').split('-- @statement'):
        if statement.strip():op.execute(statement)


def downgrade():
    raise RuntimeError('Verified offer snapshot backfill required; use forward migration or reviewed restore.')
