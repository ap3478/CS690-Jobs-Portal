"""Narrator's columns (docs/design/AG-7.md §5): scores.explanation and scores.explanation_source.

Revision ID: 0015
Revises: 0014
Create Date: 2026-11-16
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0015"
down_revision: str | None = "0014"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("scores", sa.Column("explanation", sa.Text))
    op.add_column("scores", sa.Column("explanation_source", sa.Text))
    op.create_check_constraint("ck_scores_explanation_source", "scores",
                               "explanation_source IS NULL OR explanation_source IN ('template', 'llm')")
    op.create_check_constraint("ck_scores_explanation_pair", "scores",
                               "(explanation IS NULL) = (explanation_source IS NULL)")


def downgrade() -> None:
    op.drop_constraint("ck_scores_explanation_pair", "scores", type_="check")
    op.drop_constraint("ck_scores_explanation_source", "scores", type_="check")
    op.drop_column("scores", "explanation_source")
    op.drop_column("scores", "explanation")
