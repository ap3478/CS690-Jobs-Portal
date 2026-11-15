"""Table models. Alembic migrations in `db/migrations/` are the source of the schema."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Identity,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from jobsboard.pipeline import Stage

STAGE_VALUES = tuple(s.value for s in Stage)


class Base(DeclarativeBase):
    pass


class ApplicationRow(Base):
    """One S-1 application. `seq` keeps creation order for the pipeline view (S-1.md D10).

    `posting_id` is not a foreign key yet; the postings table arrives with S-6.
    """

    __tablename__ = "applications"
    __table_args__ = (
        CheckConstraint(
            "stage IN (" + ", ".join(f"'{v}'" for v in STAGE_VALUES) + ")",
            name="ck_applications_stage",
        ),
    )

    application_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    seq: Mapped[int] = mapped_column(BigInteger, Identity(always=True), unique=True, nullable=False)
    posting_id: Mapped[str] = mapped_column(Text, index=True, nullable=False)
    applicant_id: Mapped[str] = mapped_column(Text, nullable=False)
    stage: Mapped[str] = mapped_column(String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
