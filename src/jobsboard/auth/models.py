"""Tables for offices, users and sign-in sessions (architecture.md §5)."""
from __future__ import annotations

from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from jobsboard.db.models import Base


class Role(str, Enum):
    RECRUITER = "recruiter"
    APPLICANT = "applicant"
    HIRING_MANAGER = "hiring_manager"
    SUPPORT_ADMIN = "support_admin"  # backend-design.md §3.4: reads the observability view only


class OfficeRow(Base):
    """An office and its legal entity (A-8, S-17). `country` is an ISO 3166-1 alpha-2 code
    and may be empty (AC-30). The jurisdiction is worked out from the country when an
    application is made (AG-4 R1), so it is not stored here. `transfer_basis` waits on Q-11."""

    __tablename__ = "offices"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    country: Mapped[str | None] = mapped_column(String(2))
    legal_entity: Mapped[str] = mapped_column(Text, nullable=False)
    transfer_basis: Mapped[str | None] = mapped_column(Text)


class UserRow(Base):
    """An employee account. `email` is stored lower-case. `manager_id` lets S-5 prove the
    current manager is not told about an application."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    email: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    manager_id: Mapped[str | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    office_id: Mapped[str] = mapped_column(ForeignKey("offices.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class SessionRow(Base):
    """A signed-in browser. Only the SHA-256 of the cookie's token is stored, so a copy of
    the database cannot be used to sign in."""

    __tablename__ = "sessions"

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class LoginAttemptRow(Base):
    """Failed sign-ins for one address since its last success (login-limit.md §5, A-22). The key is
    the SHA-256 of the normalized email; the address itself is not stored."""

    __tablename__ = "login_attempts"

    email_key: Mapped[str] = mapped_column(String(64), primary_key=True)
    failures: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
