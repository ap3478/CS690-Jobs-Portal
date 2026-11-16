"""S-9's erasure tables (docs/design/S-9.md §5, migration 0012). Neither holds personal data:
the application id is cleared when the request is done, and people appear only as keyed hashes."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Float, ForeignKey, Identity, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from jobsboard.db.models import Base


class ErasureRequestRow(Base):
    __tablename__ = "erasure_requests"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    origin: Mapped[str] = mapped_column(String(12), nullable=False)
    subject_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    requester_hash: Mapped[str | None] = mapped_column(String(64))
    # S-5 D4: the requester's user id, only while pending (Herald's erasure_done); cleared when done.
    requester_id: Mapped[str | None] = mapped_column(String(32), ForeignKey("users.id", ondelete="SET NULL"))
    application_id: Mapped[str | None] = mapped_column(String(32), index=True)
    jurisdiction: Mapped[str] = mapped_column(String(8), nullable=False)
    legal_entity: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(8), nullable=False)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    deadline_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    alerted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ErasureAuditRow(Base):
    __tablename__ = "erasure_audit"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    request_id: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    origin: Mapped[str] = mapped_column(String(12), nullable=False)
    subject_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    jurisdiction: Mapped[str] = mapped_column(String(8), nullable=False)
    legal_entity: Mapped[str] = mapped_column(Text, nullable=False)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    seconds_taken: Mapped[float] = mapped_column(Float, nullable=False)
    rows_deleted: Mapped[int] = mapped_column(Integer, nullable=False)
    objects_deleted: Mapped[int] = mapped_column(Integer, nullable=False)
