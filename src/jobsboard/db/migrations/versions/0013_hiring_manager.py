"""S-11 §5: postings.hiring_manager_id, the posting's one assigned hiring manager.

Revision ID: 0013
Revises: 0012
Create Date: 2026-11-16
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0013"
down_revision: str | None = "0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("postings", sa.Column(
        "hiring_manager_id", sa.String(32), sa.ForeignKey("users.id", ondelete="SET NULL",
                                                          name="fk_postings_hiring_manager_id")))


def downgrade() -> None:
    op.drop_constraint("fk_postings_hiring_manager_id", "postings", type_="foreignkey")
    op.drop_column("postings", "hiring_manager_id")
