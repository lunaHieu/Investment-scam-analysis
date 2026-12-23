"""Atomic opt-in generation ledger; existing cases/CORE policy unchanged."""
from pathlib import Path
from alembic import op
revision="0014_llm_generation"
down_revision="0013_core_sessions"
branch_labels=None
depends_on=None
def upgrade():
    op.execute(Path(__file__).with_suffix(".sql").read_text(encoding="utf8"))
def downgrade():
    op.execute("""DROP FUNCTION eng01_llm_transition(TEXT,TEXT,UUID,UUID,TEXT,JSONB,JSONB);
DROP FUNCTION eng01_llm_reserve(TEXT,TEXT,JSONB,TEXT,TEXT,TEXT,INTEGER,TIMESTAMPTZ);
DROP FUNCTION eng01_llm_scope(TEXT,TEXT,JSONB);
DROP TABLE llm_generation_attempts;
DROP TABLE llm_generation_budget;""")
