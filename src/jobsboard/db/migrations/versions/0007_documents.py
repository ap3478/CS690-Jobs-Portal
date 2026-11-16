"""Create the documents table (S-8 §5: resume upload).

Revision ID: 0007
Revises: 0006
Create Date: 2026-11-15
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TS = sa.DateTime(timezone=True)


def upgrade() -> None:
    op.create_table(
        "documents",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column(
            "application_id",
            sa.String(32),
            sa.ForeignKey("applications.application_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("filename", sa.Text, nullable=False),
        sa.Column("declared_content_type", sa.Text),
        sa.Column("upload_key", sa.Text, nullable=False),
        sa.Column("uploaded_at", TS, nullable=False),
        sa.Column("size", sa.BigInteger, nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("detected_type", sa.String(8)),
        sa.Column("storage_key", sa.Text),
        sa.Column("scan_status", sa.String(12), nullable=False),
        sa.Column("refused_reason", sa.String(20)),
        sa.Column("scan_signature", sa.Text),
        sa.Column("scan_engine_version", sa.Text),
        sa.Column("scanned_at", TS),
        sa.Column("extracted_text", sa.Text),
        sa.Column("extraction_method", sa.String(8)),
        sa.Column("pages", sa.Integer),
        sa.Column("extracted_at", TS),
        sa.CheckConstraint(
            "scan_status IN ('received', 'quarantined', 'clean', 'refused')", name="ck_documents_scan_status"
        ),
        sa.CheckConstraint(
            "detected_type IS NULL OR detected_type IN ('pdf', 'docx', 'ole', 'unknown')",
            name="ck_documents_detected_type",
        ),
        sa.CheckConstraint(
            "(scan_status = 'refused') = (refused_reason IS NOT NULL)", name="ck_documents_refused_reason"
        ),
    )
    op.create_index("ix_documents_application_id", "documents", ["application_id"])


def downgrade() -> None:
    op.drop_index("ix_documents_application_id", table_name="documents")
    op.drop_table("documents")
