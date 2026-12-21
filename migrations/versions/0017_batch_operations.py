"""Bounded batch queue and privacy-safe operational records."""
from pathlib import Path
from alembic import op
revision='0017_batch_operations'
down_revision='0016_release_admin'
branch_labels=None
depends_on=None
def upgrade():op.execute(Path(__file__).with_suffix('.sql').read_text('utf8'))
def downgrade():
    op.execute('DROP FUNCTION eng01_reference_status(text,text)')
    for signature in ('eng01_batch_create(text,text,text,jsonb,jsonb)','eng01_batch_access(text,uuid,text)',
        'eng01_batch_claim()','eng01_batch_finish(uuid,text,uuid,text,text,jsonb,text)',
        'eng01_backend_purge(integer)','eng01_trace_observe(text,uuid,text,text,integer,double precision,jsonb)',
        'eng01_operations(text,jsonb)'):
        op.execute('DROP FUNCTION '+signature)
    op.execute('DROP TABLE backend_request_traces,batch_rows,batch_jobs')
