"""Serialize active-release transitions and their audit previous_version."""
from pathlib import Path
from alembic import op

revision = '0005_release_serialization'
down_revision = '0004_metadata_integrity'
branch_labels = None
depends_on = None


def upgrade():
    for sql in Path(__file__).with_suffix('.sql').read_text(encoding='utf-8').split('-- @statement'):
        if sql.strip():op.execute(sql)


def downgrade():
    raise RuntimeError('Release audit serialization must not be silently weakened.')
