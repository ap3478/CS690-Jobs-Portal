"""Link applications to real postings and users; one per employee per posting (S-7).

Rows made before S-7 point at postings and applicants that do not exist: until S-7 the API took
any posting id and any applicant id (tests used made-up ones). Only the development and test
databases exist, so this migration deletes those rows, with their workflow runs, before adding
the foreign keys. No real data is lost. The downgrade does not bring them back.

Revision ID: 0005
Revises: 0004
Create Date: 2026-11-15
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ORPHANS = """
    SELECT a.application_id FROM applications a
    WHERE NOT EXISTS (SELECT 1 FROM postings p WHERE p.id = a.posting_id)
       OR NOT EXISTS (SELECT 1 FROM users u WHERE u.id = a.applicant_id)
"""


def upgrade() -> None:
    op.execute(f"DELETE FROM workflow_runs WHERE subject_id IN ({_ORPHANS})")
    op.execute(f"DELETE FROM applications WHERE application_id IN ({_ORPHANS})")

    op.add_column("applications", sa.Column("applied_at", sa.DateTime(timezone=True)))
    op.execute("UPDATE applications SET applied_at = created_at")
    op.alter_column("applications", "applied_at", nullable=False)

    op.alter_column("applications", "posting_id", type_=sa.String(32), existing_nullable=False)
    op.alter_column("applications", "applicant_id", type_=sa.String(32), existing_nullable=False)
    op.create_foreign_key("fk_applications_posting", "applications", "postings", ["posting_id"], ["id"])
    op.create_foreign_key("fk_applications_applicant", "applications", "users", ["applicant_id"], ["id"])
    op.create_unique_constraint("uq_applications_posting_applicant", "applications", ["posting_id", "applicant_id"])
    op.create_index("ix_applications_applicant_id", "applications", ["applicant_id"])


def downgrade() -> None:
    op.drop_index("ix_applications_applicant_id", table_name="applications")
    op.drop_constraint("uq_applications_posting_applicant", "applications", type_="unique")
    op.drop_constraint("fk_applications_applicant", "applications", type_="foreignkey")
    op.drop_constraint("fk_applications_posting", "applications", type_="foreignkey")
    op.alter_column("applications", "applicant_id", type_=sa.Text, existing_nullable=False)
    op.alter_column("applications", "posting_id", type_=sa.Text, existing_nullable=False)
    op.drop_column("applications", "applied_at")
