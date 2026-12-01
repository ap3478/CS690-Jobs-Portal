"""backend-design.md §1.2 and §3.4: the `support_admin` role (ledger entry 89).

Revision ID: 0020
Revises: 0019
Create Date: 2026-12-01
"""
from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0020"
down_revision: str | None = "0019"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role", "users", "role IN ('recruiter', 'applicant', 'hiring_manager', 'support_admin')"
    )


def downgrade() -> None:
    op.execute("DELETE FROM users WHERE role = 'support_admin'")
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint("ck_users_role", "users", "role IN ('recruiter', 'applicant', 'hiring_manager')")
