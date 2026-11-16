"""Table models. Alembic migrations in `db/migrations/` are the source of the schema."""
from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from jobsboard.pipeline import Stage

STAGE_VALUES = tuple(s.value for s in Stage)


class Base(DeclarativeBase):
    pass


class ApplicationRow(Base):
    """One application. `seq` keeps creation order for the pipeline view (S-1.md D10).
    Since S-7 (migration 0005) it points at a real posting and a real user, and an employee
    has at most one application per posting (A-13)."""

    __tablename__ = "applications"
    __table_args__ = (
        CheckConstraint(
            "stage IN (" + ", ".join(f"'{v}'" for v in STAGE_VALUES) + ")",
            name="ck_applications_stage",
        ),
        UniqueConstraint("posting_id", "applicant_id", name="uq_applications_posting_applicant"),
    )

    application_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    seq: Mapped[int] = mapped_column(BigInteger, Identity(always=True), unique=True, nullable=False)
    posting_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("postings.id", name="fk_applications_posting"), index=True, nullable=False
    )
    applicant_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("users.id", name="fk_applications_applicant"), index=True, nullable=False
    )
    stage: Mapped[str] = mapped_column(String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    applied_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    # S-17 R2: written once, by the request that creates the application, never changed.
    jurisdiction: Mapped[str] = mapped_column(String(8), nullable=False)
    compliance_profile_version: Mapped[str | None] = mapped_column(Text)
    notice_version: Mapped[str | None] = mapped_column(Text)
    notice_ack_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    lawful_basis: Mapped[str | None] = mapped_column(Text)
    # AG-4 R7, R8: written by Warden (and S-6's close for retention_until).
    retention_until: Mapped[date | None] = mapped_column(Date)
    llm_allowed: Mapped[bool | None] = mapped_column(Boolean)
    # S-9 D6: set by an erasure request; the application is hidden and frozen from then on.
    erasure_requested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # S-13 §5: the stage an application was rejected from (never returned to anyone).
    stage_before_rejection: Mapped[str | None] = mapped_column(Text)
