"""Lineage, source TTL, transactional verification, knowledge releases, least privilege."""
from pathlib import Path
from alembic import op

revision = "0002_db_integrity"
down_revision = "0001_eng01_foundation"
branch_labels = None
depends_on = None


def upgrade():
    sql = Path(__file__).with_suffix('.sql').read_text(encoding='utf-8')
    for statement in sql.split('-- @statement'):
        if statement.strip():
            op.execute(statement)


def downgrade():
    raise RuntimeError('Explicit restore/backfill review required; do not silently discard lineage, releases or source history.')
