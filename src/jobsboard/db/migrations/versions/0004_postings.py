"""Create postings and posting_skills (S-6: post a job).

Revision ID: 0004
Revises: 0003
Create Date: 2026-11-15
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TS = sa.DateTime(timezone=True)


def upgrade() -> None:
    op.create_table(
        "postings",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("level", sa.Text, nullable=False),
        sa.Column("location", sa.Text, nullable=False),
        sa.Column("office_id", sa.String(32), sa.ForeignKey("offices.id"), nullable=False),
        sa.Column("status", sa.String(8), nullable=False),
        sa.Column("created_by", sa.String(32), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", TS, nullable=False),
        sa.Column("closed_at", TS),
        sa.CheckConstraint("status IN ('open', 'closed')", name="ck_postings_status"),
        sa.CheckConstraint(
            "(status = 'open' AND closed_at IS NULL) OR (status = 'closed' AND closed_at IS NOT NULL)",
            name="ck_postings_closed_at",
        ),
    )
    op.create_index("ix_postings_board", "postings", ["status", "created_at"])
    op.create_table(
        "posting_skills",
        sa.Column(
            "posting_id",
            sa.String(32),
            sa.ForeignKey("postings.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("kind", sa.String(9), nullable=False),
        sa.Column("position", sa.Integer, nullable=False),
        sa.Column("skill", sa.Text, nullable=False),
        sa.Column("normalized", sa.Text, nullable=False),
        sa.PrimaryKeyConstraint("posting_id", "kind", "position"),
        sa.UniqueConstraint("posting_id", "normalized"),
        sa.CheckConstraint("kind IN ('required', 'preferred')", name="ck_posting_skills_kind"),
    )


def downgrade() -> None:
    op.drop_table("posting_skills")
    op.drop_index("ix_postings_board", table_name="postings")
    op.drop_table("postings")
