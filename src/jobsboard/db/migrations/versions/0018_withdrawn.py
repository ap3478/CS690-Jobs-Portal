"""S-10 §5: applications.stage also allows Withdrawn.

The downgrade refuses while any application is Withdrawn, rather than turning a withdrawal into a
rejection (E-6).

Revision ID: 0018
Revises: 0017
Create Date: 2026-11-16
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0018"
down_revision: str | None = "0017"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

OLD = ("Applied", "Screened", "Interview", "Offer", "Rejected")
NEW = OLD + ("Withdrawn",)


def _check(stages: tuple[str, ...]) -> str:
    return "stage IN (" + ", ".join(f"'{s}'" for s in stages) + ")"


def upgrade() -> None:
    op.drop_constraint("ck_applications_stage", "applications", type_="check")
    op.create_check_constraint("ck_applications_stage", "applications", _check(NEW))


def downgrade() -> None:
    count = op.get_bind().execute(sa.text("SELECT count(*) FROM applications WHERE stage = 'Withdrawn'")).scalar_one()
    if count:
        raise RuntimeError(f"{count} applications are Withdrawn; downgrading would lose that (S-10 §5)")
    op.drop_constraint("ck_applications_stage", "applications", type_="check")
    op.create_check_constraint("ck_applications_stage", "applications", _check(OLD))
