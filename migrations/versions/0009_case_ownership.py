"""Owner authentication, scoped verification credentials and case authorization."""
from pathlib import Path

from alembic import op

revision = "0009_case_ownership"
down_revision = "0008_agent_verification"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(Path(__file__).with_suffix(".sql").read_text(encoding="utf8"))


def downgrade():
    raise RuntimeError("Keep ownership and audit records. Disable the pilot routes to roll back access.")
