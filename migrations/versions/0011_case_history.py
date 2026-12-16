"""Read-only owner history and scoped feedback lists."""
from pathlib import Path
from alembic import op

revision = "0011_case_history"
down_revision = "0010_case_feedback"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(Path(__file__).with_suffix(".sql").read_text(encoding="utf8"))


def downgrade():
    raise RuntimeError("Disable the pilot history endpoints to roll back access.")
