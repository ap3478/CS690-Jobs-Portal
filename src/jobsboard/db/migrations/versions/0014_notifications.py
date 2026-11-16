"""Herald's tables (docs/design/AG-8.md §5) and erasure_requests.requester_id (S-5 D4).

Revision ID: 0014
Revises: 0013
Create Date: 2026-11-16
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0014"
down_revision: str | None = "0013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

KINDS = "kind IN ('applied', 'new_application', 'file_refused', 'erasure_done')"


def upgrade() -> None:
    op.create_table(
        "notification_events",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("application_id", sa.String(32),
                  sa.ForeignKey("applications.application_id", ondelete="CASCADE"), index=True),
        sa.Column("user_id", sa.String(32), sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("data", JSONB, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(KINDS, name="ck_notification_events_kind"),
    )
    op.create_table(
        "notifications",
        sa.Column("id", sa.BigInteger, sa.Identity(), primary_key=True),
        sa.Column("event_id", sa.String(32), sa.ForeignKey("notification_events.id", ondelete="CASCADE"),
                  nullable=False),
        sa.Column("user_id", sa.String(32), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("application_id", sa.String(32),
                  sa.ForeignKey("applications.application_id", ondelete="CASCADE"), index=True),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("text", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("event_id", "user_id", name="uq_notifications_event_user"),
    )
    op.create_index("ix_notifications_user_id_id", "notifications", ["user_id", "id"])
    op.add_column("erasure_requests", sa.Column(
        "requester_id", sa.String(32), sa.ForeignKey("users.id", ondelete="SET NULL",
                                                     name="fk_erasure_requests_requester_id")))


def downgrade() -> None:
    op.drop_constraint("fk_erasure_requests_requester_id", "erasure_requests", type_="foreignkey")
    op.drop_column("erasure_requests", "requester_id")
    op.drop_index("ix_notifications_user_id_id", table_name="notifications")
    op.drop_table("notifications")
    op.drop_table("notification_events")
