"""Create storage_alerts: when each storage alert email was last sent (S-8 R6, A-14).

Revision ID: 0008
Revises: 0007
Create Date: 2026-11-15
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "storage_alerts",
        sa.Column("kind", sa.String(8), primary_key=True),
        sa.Column("last_sent_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("kind IN ('warning', 'full')", name="ck_storage_alerts_kind"),
    )


def downgrade() -> None:
    op.drop_table("storage_alerts")
