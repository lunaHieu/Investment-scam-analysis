"""Immutable intake assessments, source lineage and owner-scoped creation."""
from pathlib import Path
from alembic import op

revision = "0012_case_assessments"
down_revision = "0011_case_history"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(Path(__file__).with_suffix(".sql").read_text(encoding="utf8"))


def downgrade():
    raise RuntimeError("Retain assessment lineage. Disable pilot endpoints.")
