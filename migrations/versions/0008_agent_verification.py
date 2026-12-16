"""Pilot B storage alongside the existing ADD-01 tables."""
from pathlib import Path

from alembic import op

revision = "0008_agent_verification"
down_revision = "0007_security_boundaries"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(Path(__file__).with_suffix(".sql").read_text(encoding="utf8"))


def downgrade():
    raise RuntimeError("Disable the verification API and retain its history.")
