"""S-4 scores in PostgreSQL: the `scores` table (migration 0006) and save_score (S-4 §4, §5)."""
from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from decimal import Decimal
from fractions import Fraction
from typing import Any

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, insert
from sqlalchemy.orm import Mapped, Session, mapped_column

import jobsboard.db.models  # noqa: F401  (the applications table that scores point at)
from jobsboard.db.models import Base
from jobsboard.scoring import SCORER_VERSION, Score

Clock = Callable[[], datetime]


class ScoreRow(Base):
    __tablename__ = "scores"
    __table_args__ = (CheckConstraint("fit_score BETWEEN 0 AND 100", name="ck_scores_fit_score"),)

    application_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("applications.application_id", ondelete="CASCADE"), primary_key=True
    )
    fit_score: Mapped[int] = mapped_column(Integer, nullable=False)
    matched_required: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    missing_required: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    matched_preferred: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    missing_preferred: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    meets_minimum: Mapped[bool] = mapped_column(Boolean, nullable=False)
    w_req: Mapped[Decimal] = mapped_column(Numeric, nullable=False)
    w_pref: Mapped[Decimal] = mapped_column(Numeric, nullable=False)
    scorer_version: Mapped[str] = mapped_column(Text, nullable=False)
    scored_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    explanation: Mapped[str | None] = mapped_column(Text)  # AG-7 §5
    explanation_source: Mapped[str | None] = mapped_column(Text)


def _decimal(f: Fraction) -> Decimal:
    return Decimal(f.numerator) / Decimal(f.denominator)


def save_score(
    session: Session,
    application_id: str,
    score: Score,
    *,
    w_req: Fraction,
    w_pref: Fraction,
    now: Clock,
) -> None:
    """Insert or replace the application's score (AG-6 R4: re-scoring replaces it). Gauge
    (AG-6) calls this; tests may call it directly. No endpoint sets a score (S-4 D3)."""
    values: dict[str, Any] = {
        "application_id": application_id,
        "fit_score": score.fit_score,
        "matched_required": list(score.matched_required),
        "missing_required": list(score.missing_required),
        "matched_preferred": list(score.matched_preferred),
        "missing_preferred": list(score.missing_preferred),
        "meets_minimum": score.meets_minimum,
        "w_req": _decimal(w_req),
        "w_pref": _decimal(w_pref),
        "scorer_version": SCORER_VERSION,
        "scored_at": now(),
        # AG-7 §5: a new score never keeps the old explanation; Narrator writes the new one.
        "explanation": None,
        "explanation_source": None,
    }
    stmt = insert(ScoreRow).values(**values)
    session.execute(stmt.on_conflict_do_update(
        index_elements=[ScoreRow.application_id],
        set_={k: stmt.excluded[k] for k in values if k != "application_id"},
    ))


def score_view(session: Session, application_id: str) -> dict[str, Any]:
    """The score part of GET /applications/{id}; nulls and empty lists before scoring (D4)."""
    row = session.get(ScoreRow, application_id)
    if row is None:
        return {
            "fit_score": None, "matched_required": [], "missing_required": [], "matched_preferred": [],
            "missing_preferred": [], "meets_minimum": None, "weights": None, "scorer_version": None,
            "scored_at": None, "explanation": None,
        }
    return {
        "fit_score": row.fit_score,
        "matched_required": row.matched_required,
        "missing_required": row.missing_required,
        "matched_preferred": row.matched_preferred,
        "missing_preferred": row.missing_preferred,
        "meets_minimum": row.meets_minimum,
        "weights": {"required": float(row.w_req), "preferred": float(row.w_pref)},
        "scorer_version": row.scorer_version,
        "scored_at": row.scored_at.astimezone(UTC).isoformat(),
        "explanation": row.explanation,  # S-12 §4; the source is stored only
    }
