"""Erasure (docs/design/S-9.md §5): applications.erasure_requested_at, erasure_requests and
erasure_audit.

Revision ID: 0012
Revises: 0011
Create Date: 2026-11-16
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0012"
down_revision: str | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("applications", sa.Column("erasure_requested_at", sa.DateTime(timezone=True)))
    op.create_table(
        "erasure_requests",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("origin", sa.String(12), nullable=False),
        sa.Column("subject_hash", sa.String(64), nullable=False),
        sa.Column("requester_hash", sa.String(64)),
        sa.Column("application_id", sa.String(32)),
        sa.Column("jurisdiction", sa.String(8), nullable=False),
        sa.Column("legal_entity", sa.Text, nullable=False),
        sa.Column("status", sa.String(8), nullable=False),
        sa.Column("requested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deadline_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("alerted_at", sa.DateTime(timezone=True)),
        sa.Column("completed_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("origin IN ('applicant', 'retention')", name="ck_erasure_requests_origin"),
        sa.CheckConstraint("status IN ('pending', 'done')", name="ck_erasure_requests_status"),
    )
    op.create_index("ux_erasure_requests_pending", "erasure_requests", ["subject_hash"], unique=True,
                    postgresql_where=sa.text("status = 'pending'"))
    op.create_index("ix_erasure_requests_application_id", "erasure_requests", ["application_id"])
    op.create_table(
        "erasure_audit",
        sa.Column("id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("request_id", sa.String(32), nullable=False, unique=True),
        sa.Column("origin", sa.String(12), nullable=False),
        sa.Column("subject_hash", sa.String(64), nullable=False),
        sa.Column("jurisdiction", sa.String(8), nullable=False),
        sa.Column("legal_entity", sa.Text, nullable=False),
        sa.Column("requested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("seconds_taken", sa.Float, nullable=False),
        sa.Column("rows_deleted", sa.Integer, nullable=False),
        sa.Column("objects_deleted", sa.Integer, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("erasure_audit")
    op.drop_index("ix_erasure_requests_application_id", table_name="erasure_requests")
    op.drop_index("ux_erasure_requests_pending", table_name="erasure_requests")
    op.drop_table("erasure_requests")
    op.drop_column("applications", "erasure_requested_at")
