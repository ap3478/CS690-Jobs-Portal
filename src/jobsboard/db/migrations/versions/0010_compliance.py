"""Warden's data (docs/design/AG-4.md §5): documents.redacted_text, compliance_findings, and the
application's retention date and LLM flag.

Revision ID: 0010
Revises: 0009
Create Date: 2026-11-15
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("documents", sa.Column("redacted_text", sa.Text))
    op.create_table(
        "compliance_findings",
        sa.Column("id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("document_id", sa.String(32), sa.ForeignKey("documents.id", ondelete="CASCADE"), nullable=False),
        sa.Column("kind", sa.String(40), nullable=False),
        sa.Column("action", sa.String(12), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("action IN ('redacted', 'flagged')", name="ck_compliance_findings_action"),
    )
    op.create_index("ix_compliance_findings_document_id", "compliance_findings", ["document_id"])
    op.add_column("applications", sa.Column("retention_until", sa.Date))
    op.add_column("applications", sa.Column("llm_allowed", sa.Boolean))


def downgrade() -> None:
    op.drop_column("applications", "llm_allowed")
    op.drop_column("applications", "retention_until")
    op.drop_index("ix_compliance_findings_document_id", table_name="compliance_findings")
    op.drop_table("compliance_findings")
    op.drop_column("documents", "redacted_text")
