"""S-13 §5 and AG-8 §5: applications.stage_before_rejection, and the stage_changed event kind.

Revision ID: 0016
Revises: 0015
Create Date: 2026-11-16
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0016"
down_revision: str | None = "0015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

OLD_KINDS = "kind IN ('applied', 'new_application', 'file_refused', 'erasure_done')"
NEW_KINDS = "kind IN ('applied', 'new_application', 'file_refused', 'erasure_done', 'stage_changed')"


def upgrade() -> None:
    op.add_column("applications", sa.Column("stage_before_rejection", sa.Text))
    op.create_check_constraint("ck_applications_stage_before_rejection", "applications",
                               "stage_before_rejection IS NULL OR "
                               "stage_before_rejection IN ('Applied', 'Screened', 'Interview')")
    op.drop_constraint("ck_notification_events_kind", "notification_events", type_="check")
    op.create_check_constraint("ck_notification_events_kind", "notification_events", NEW_KINDS)


def downgrade() -> None:
    op.execute("DELETE FROM notification_events WHERE kind = 'stage_changed'")
    op.drop_constraint("ck_notification_events_kind", "notification_events", type_="check")
    op.create_check_constraint("ck_notification_events_kind", "notification_events", OLD_KINDS)
    op.drop_constraint("ck_applications_stage_before_rejection", "applications", type_="check")
    op.drop_column("applications", "stage_before_rejection")
