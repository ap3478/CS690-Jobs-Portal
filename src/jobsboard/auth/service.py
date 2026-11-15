"""Signing in and out, and finding the user behind a session cookie."""
from __future__ import annotations

import hashlib
import secrets
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from jobsboard import settings
from jobsboard.auth.models import SessionRow, UserRow
from jobsboard.auth.passwords import (
    dummy_hash,
    hash_password,
    needs_rehash,
    verify_password,
)

Clock = Callable[[], datetime]


def utcnow() -> datetime:
    return datetime.now(UTC)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def authenticate(s: Session, email: str, password: str) -> UserRow | None:
    """The user if the email and password match, else None. An unknown email still runs
    one password check, so it is not faster to answer than a wrong password."""
    user = s.execute(
        select(UserRow).where(UserRow.email == normalize_email(email))
    ).scalar_one_or_none()
    if user is None:
        verify_password(dummy_hash(), password)
        return None
    if not verify_password(user.password_hash, password):
        return None
    if needs_rehash(user.password_hash):
        user.password_hash = hash_password(password)
    return user


def create_session(s: Session, user: UserRow, *, now: Clock = utcnow) -> str:
    """Start a session and return the token for the cookie (only its hash is stored)."""
    token = secrets.token_urlsafe(32)
    t = now()
    s.add(
        SessionRow(
            token_hash=_token_hash(token),
            user_id=user.id,
            created_at=t,
            expires_at=t + timedelta(hours=settings.SESSION_HOURS),
        )
    )
    return token


def user_for_token(s: Session, token: str, *, now: Clock = utcnow) -> UserRow | None:
    """The signed-in user, or None if the token is unknown or its session has expired.
    An expired session is deleted."""
    row = s.get(SessionRow, _token_hash(token))
    if row is None:
        return None
    if row.expires_at <= now():
        s.delete(row)
        return None
    return s.get(UserRow, row.user_id)


def end_session(s: Session, token: str) -> None:
    s.execute(delete(SessionRow).where(SessionRow.token_hash == _token_hash(token)))
