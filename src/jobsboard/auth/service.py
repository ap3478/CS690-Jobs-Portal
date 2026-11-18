"""Signing in and out, and finding the user behind a session cookie."""
from __future__ import annotations

import hashlib
import logging
import math
import secrets
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from jobsboard import settings
from jobsboard.auth.models import LoginAttemptRow, SessionRow, UserRow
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


log = logging.getLogger(__name__)


@dataclass(frozen=True)
class SignInResult:
    """login-limit.md §4: `user` when signed in, `locked_for_seconds` while the address is locked,
    neither for a wrong email or password."""

    user: UserRow | None = None
    locked_for_seconds: int | None = None


def email_key(email: str) -> str:
    return hashlib.sha256(normalize_email(email).encode("utf-8")).hexdigest()


def sign_in(s: Session, email: str, password: str, *, now: Clock = utcnow) -> SignInResult:
    """R1–R6: check and count an attempt in the caller's transaction. Never raises for a refusal,
    so the caller's transaction commits the count; the caller answers 401 or 429 afterwards."""
    key, t = email_key(email), now()
    s.execute(insert(LoginAttemptRow).values(email_key=key, failures=0).on_conflict_do_nothing())
    row = s.execute(select(LoginAttemptRow).where(LoginAttemptRow.email_key == key).with_for_update()).scalar_one()
    if row.locked_until is not None:
        if row.locked_until > t:  # R3: no password check, no count, no extension
            return SignInResult(locked_for_seconds=max(1, math.ceil((row.locked_until - t).total_seconds())))
        row.locked_until, row.failures = None, 0  # R4
    user = authenticate(s, email, password)
    if user is not None:
        s.delete(row)  # R5
        return SignInResult(user=user)
    row.failures += 1  # R1
    if row.failures >= settings.LOGIN_MAX_FAILURES:  # R2: this request still gets 401
        row.failures, row.locked_until = 0, t + timedelta(minutes=settings.LOGIN_LOCK_MINUTES)
        log.info("sign-in locked for %d minutes after %d failures", settings.LOGIN_LOCK_MINUTES,
                 settings.LOGIN_MAX_FAILURES)
    return SignInResult()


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
