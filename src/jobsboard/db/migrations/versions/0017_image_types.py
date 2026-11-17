"""S-14 §5: documents.detected_type also allows jpeg and png.

Revision ID: 0017
Revises: 0016
Create Date: 2026-11-16
"""
from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0017"
down_revision: str | None = "0016"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

OLD = "detected_type IS NULL OR detected_type IN ('pdf', 'docx', 'ole', 'unknown')"
NEW = "detected_type IS NULL OR detected_type IN ('pdf', 'docx', 'ole', 'unknown', 'jpeg', 'png')"


def upgrade() -> None:
    op.drop_constraint("ck_documents_detected_type", "documents", type_="check")
    op.create_check_constraint("ck_documents_detected_type", "documents", NEW)


def downgrade() -> None:
    op.execute("UPDATE documents SET detected_type = 'unknown' WHERE detected_type IN ('jpeg', 'png')")
    op.drop_constraint("ck_documents_detected_type", "documents", type_="check")
    op.create_check_constraint("ck_documents_detected_type", "documents", OLD)
