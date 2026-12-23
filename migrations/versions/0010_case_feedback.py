"""Owner feedback and per-case reviewer grants."""
from pathlib import Path
from alembic import op

revision = "0010_case_feedback"
down_revision = "0009_case_ownership"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(Path(__file__).with_suffix(".sql").read_text(encoding="utf8"))


def downgrade():
    raise RuntimeError("Keep feedback history. Disable the pilot endpoints to roll back.")
