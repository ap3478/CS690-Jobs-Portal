"""Create the scores table (S-4: fit score).

Revision ID: 0006
Revises: 0005
Create Date: 2026-11-15
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "scores",
        sa.Column(
            "application_id",
            sa.String(32),
            sa.ForeignKey("applications.application_id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("fit_score", sa.Integer, nullable=False),
        sa.Column("matched_required", postgresql.JSONB, nullable=False),
        sa.Column("missing_required", postgresql.JSONB, nullable=False),
        sa.Column("matched_preferred", postgresql.JSONB, nullable=False),
        sa.Column("missing_preferred", postgresql.JSONB, nullable=False),
        sa.Column("meets_minimum", sa.Boolean, nullable=False),
        sa.Column("w_req", sa.Numeric, nullable=False),
        sa.Column("w_pref", sa.Numeric, nullable=False),
        sa.Column("scorer_version", sa.Text, nullable=False),
        sa.Column("scored_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("fit_score BETWEEN 0 AND 100", name="ck_scores_fit_score"),
    )


def downgrade() -> None:
    op.drop_table("scores")
