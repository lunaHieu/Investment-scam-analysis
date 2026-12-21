"""Read-only owner-scoped generation lookup; no new tables or reservations."""
from pathlib import Path
from alembic import op
revision='0015_llm_attempt_lookup'
down_revision='0014_llm_generation'
branch_labels=None
depends_on=None
def upgrade():op.execute(Path(__file__).with_suffix('.sql').read_text('utf8'))
def downgrade():op.execute('DROP FUNCTION eng01_llm_lookup(TEXT,TEXT,JSONB,TEXT,TEXT,TEXT)')
