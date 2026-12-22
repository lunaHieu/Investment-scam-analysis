"""Persistent internal pilot admission and incident metadata."""
from pathlib import Path
from alembic import op
revision='0019_internal_pilot'
down_revision='0018_admin_workbench'
branch_labels=None
depends_on=None

def upgrade():op.execute(Path(__file__).with_suffix('.sql').read_text('utf8'))

def downgrade():
    op.execute("DO $$ BEGIN IF EXISTS(SELECT 1 FROM pilot_events) THEN RAISE EXCEPTION 'Export pilot journal before downgrade'; END IF; END $$")
    op.execute('DROP TRIGGER pilot_token ON case_verify_tokens; DROP FUNCTION eng01_pilot_token_event()')
    op.execute('DROP TRIGGER pilot_delete ON analysis_requests; DROP TRIGGER pilot_revoke ON case_principals; DROP FUNCTION eng01_pilot_erasure_event()')
    op.execute('DROP TRIGGER pilot_batch_row ON batch_rows; DROP FUNCTION eng01_pilot_batch_guard(); ALTER TABLE batch_rows DROP COLUMN pilot_epoch')
    op.execute('DROP TRIGGER pilot_intake ON analysis_requests; DROP TRIGGER pilot_core ON core_sessions; DROP TRIGGER pilot_command ON core_commands; DROP TRIGGER pilot_batch ON batch_jobs')
    op.execute('DROP FUNCTION eng01_pilot_initialize(),eng01_pilot_validate_claim(jsonb)')
    op.execute('DROP FUNCTION eng01_pilot_operation(text,text,text,jsonb),eng01_pilot_guard(),eng01_pilot_admit()')
    op.execute('DROP TABLE pilot_events,pilot_state')
