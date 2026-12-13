"""Reject ambiguous/null lineage and raw payloads in persistent metadata."""
from pathlib import Path
from alembic import op

revision = "0004_metadata_integrity"
down_revision = "0003_verification_pinning"
branch_labels = None
depends_on = None


def upgrade():
    for statement in Path(__file__).with_suffix('.sql').read_text(encoding='utf-8').split('-- @statement'):
        if statement.strip():op.execute(statement)


def downgrade():
    raise RuntimeError('Use a reviewed forward migration; do not weaken persistent metadata protection silently.')
