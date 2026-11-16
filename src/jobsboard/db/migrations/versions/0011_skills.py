"""Scout's tables (docs/design/AG-5.md §5): application_skills and skill_extractions.

Revision ID: 0011
Revises: 0010
Create Date: 2026-11-16
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _common() -> list[sa.Column]:
    return [
        sa.Column("application_id", sa.String(32),
                  sa.ForeignKey("applications.application_id", ondelete="CASCADE"), primary_key=True),
        sa.Column("document_id", sa.String(32), sa.ForeignKey("documents.id", ondelete="CASCADE"), nullable=False),
        sa.Column("source", sa.String(8), nullable=False),
        sa.Column("prompt_version", sa.Text),
        sa.Column("extracted_at", sa.DateTime(timezone=True), nullable=False),
    ]


def upgrade() -> None:
    op.create_table(
        "application_skills",
        *_common(),
        sa.Column("normalized", sa.Text, primary_key=True),
        sa.Column("skill", sa.Text, nullable=False),
        sa.CheckConstraint("source IN ('rules', 'llm')", name="ck_application_skills_source"),
    )
    op.create_index("ix_application_skills_document_id", "application_skills", ["document_id"])
    op.create_table(
        "skill_extractions",
        *_common(),
        sa.Column("skill_count", sa.Integer, nullable=False),
        sa.CheckConstraint("source IN ('rules', 'llm')", name="ck_skill_extractions_source"),
    )
    op.create_index("ix_skill_extractions_document_id", "skill_extractions", ["document_id"])


def downgrade() -> None:
    op.drop_index("ix_skill_extractions_document_id", table_name="skill_extractions")
    op.drop_table("skill_extractions")
    op.drop_index("ix_application_skills_document_id", table_name="application_skills")
    op.drop_table("application_skills")
