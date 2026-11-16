"""Freeze each application's jurisdiction and its privacy-notice acknowledgement (S-17 §5).

Existing rows get `jurisdiction` by the same rule as `jobsboard.compliance.jurisdiction.resolve`,
written here in SQL from the applicant's and the posting's offices (both NOT NULL). The other new
columns stay NULL for them. The country lists are copied here, not imported, so this migration
never changes when the code does.

Revision ID: 0009
Revises: 0008
Create Date: 2026-11-15
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_UK = ("GB", "UK", "JE", "GG", "IM", "GI")
_EEA = tuple("AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()) + (
    "IS", "LI", "NO", "EL")


def _of_country(column: str) -> str:
    code = f"upper(trim(coalesce({column}, '')))"
    uk = ", ".join(f"'{c}'" for c in _UK)
    eea = ", ".join(f"'{c}'" for c in _EEA)
    return (f"CASE WHEN {code} IN ({uk}) THEN 'UK' WHEN {code} IN ({eea}) THEN 'EU' "
            f"WHEN {code} ~ '^[A-Z]{{2}}$' THEN 'OTHER' ELSE 'EU' END")


def upgrade() -> None:
    op.add_column("applications", sa.Column("jurisdiction", sa.String(8)))
    op.add_column("applications", sa.Column("compliance_profile_version", sa.Text))
    op.add_column("applications", sa.Column("notice_version", sa.Text))
    op.add_column("applications", sa.Column("notice_ack_at", sa.DateTime(timezone=True)))
    op.add_column("applications", sa.Column("lawful_basis", sa.Text))

    posting = _of_country("po.country")
    applicant = _of_country("ao.country")
    op.execute(f"""
        UPDATE applications a
        SET jurisdiction = CASE WHEN ({posting}) <> 'OTHER' THEN ({posting}) ELSE ({applicant}) END
        FROM postings p, offices po, users u, offices ao
        WHERE p.id = a.posting_id AND po.id = p.office_id AND u.id = a.applicant_id AND ao.id = u.office_id
    """)
    op.alter_column("applications", "jurisdiction", nullable=False)
    op.create_check_constraint("ck_applications_jurisdiction", "applications",
                               "jurisdiction IN ('UK', 'EU', 'OTHER')")
    op.create_check_constraint("ck_applications_lawful_basis", "applications",
                               "lawful_basis IS NULL OR lawful_basis = 'legitimate_interests'")


def downgrade() -> None:
    op.drop_constraint("ck_applications_lawful_basis", "applications", type_="check")
    op.drop_constraint("ck_applications_jurisdiction", "applications", type_="check")
    for column in ("lawful_basis", "notice_ack_at", "notice_version", "compliance_profile_version", "jurisdiction"):
        op.drop_column("applications", column)
