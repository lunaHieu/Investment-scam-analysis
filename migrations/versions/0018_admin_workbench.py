"""Internal admin catalog and metadata projections."""
from pathlib import Path
from alembic import op
revision='0018_admin_workbench'
down_revision='0017_batch_operations'
branch_labels=None
depends_on=None
def upgrade():op.execute(Path(__file__).with_suffix('.sql').read_text('utf8'))
def downgrade():
    op.execute('DROP FUNCTION eng01_backend_purge(integer)')
    op.execute('ALTER FUNCTION eng01_backend_purge_b08(integer) RENAME TO eng01_backend_purge')
    op.execute('ALTER TABLE backend_request_traces DROP COLUMN traffic_kind')
    op.execute('DROP FUNCTION eng01_admin_workbench(text,text,jsonb)')
    op.execute('DROP FUNCTION eng01_admin_release(text,text,text,text,text,jsonb)')
    op.execute('DROP TABLE admin_release_commands')
    op.execute('DROP TABLE admin_query_snapshots,admin_catalog,admin_feedback_quarantine,admin_policy_comparisons')
