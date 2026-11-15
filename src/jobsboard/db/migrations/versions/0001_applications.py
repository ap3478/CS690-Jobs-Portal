"""Create the applications table (S-1 status pipeline).

Revision ID: 0001
Revises:
Create Date: 2026-11-15
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Written out here, not imported, so this migration never changes when the code does.
STAGES = ("Applied", "Screened", "Interview", "Offer", "Rejected")


def upgrade() -> None:
    op.create_table(
        "applications",
        sa.Column("application_id", sa.String(32), primary_key=True),
        sa.Column("seq", sa.BigInteger, sa.Identity(always=True), nullable=False, unique=True),
        sa.Column("posting_id", sa.Text, nullable=False),
        sa.Column("applicant_id", sa.Text, nullable=False),
        sa.Column("stage", sa.String(16), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "stage IN (" + ", ".join(f"'{s}'" for s in STAGES) + ")",
            name="ck_applications_stage",
        ),
    )
    op.create_index("ix_applications_posting_id", "applications", ["posting_id"])


def downgrade() -> None:
    op.drop_index("ix_applications_posting_id", table_name="applications")
    op.drop_table("applications")
