"""Sign-in endpoints and the request checks other endpoints use.

- `CurrentUser`: the signed-in user, or 401 `{"detail": {"error": "not_signed_in"}}`.
- `require_role(...)`: the signed-in user if their role is allowed, or 403
  `{"detail": {"error": "forbidden"}}`.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StrictStr

from jobsboard import settings
from jobsboard.auth.models import Role, UserRow
from jobsboard.auth.service import (
    create_session,
    end_session,
    sign_in,
    user_for_token,
)
from jobsboard.db.engine import transaction


class NotSignedIn(Exception):
    """No valid session cookie: 401."""


class Forbidden(Exception):
    """Signed in, but the role may not do this: 403."""


class InvalidCredentials(Exception):
    """Wrong email or password: 401 (the same answer for both)."""


class TooManyAttempts(Exception):
    """login-limit.md §4: the address is locked; 429 with the seconds left."""

    def __init__(self, retry_after_seconds: int) -> None:
        super().__init__(f"sign-in locked for {retry_after_seconds} s")
        self.retry_after_seconds = retry_after_seconds


@dataclass(frozen=True)
class SignedInUser:
    id: str
    email: str
    display_name: str
    role: Role
    office_id: str
    manager_id: str | None

    @classmethod
    def from_row(cls, row: UserRow) -> SignedInUser:
        return cls(
            id=row.id,
            email=row.email,
            display_name=row.display_name,
            role=Role(row.role),
            office_id=row.office_id,
            manager_id=row.manager_id,
        )

    def as_json(self) -> dict[str, str | None]:
        return {
            "user_id": self.id,
            "email": self.email,
            "display_name": self.display_name,
            "role": self.role.value,
            "office_id": self.office_id,
        }


SessionCookie = Annotated[str | None, Cookie(alias=settings.SESSION_COOKIE_NAME)]


def current_user(token: SessionCookie = None) -> SignedInUser:
    if not token:
        raise NotSignedIn()
    # Raise only after the transaction commits, so deleting an expired session sticks.
    with transaction() as s:
        row = user_for_token(s, token)
        user = SignedInUser.from_row(row) if row is not None else None
    if user is None:
        raise NotSignedIn()
    return user


CurrentUser = Annotated[SignedInUser, Depends(current_user)]


def require_role(*roles: Role) -> Callable[[SignedInUser], SignedInUser]:
    allowed = frozenset(roles)

    def check(user: CurrentUser) -> SignedInUser:
        if user.role not in allowed:
            raise Forbidden()
        return user

    return check


Recruiter = Annotated[SignedInUser, Depends(require_role(Role.RECRUITER))]
SupportAdmin = Annotated[SignedInUser, Depends(require_role(Role.SUPPORT_ADMIN))]


def not_signed_in_response() -> JSONResponse:
    return JSONResponse(status_code=401, content={"detail": {"error": "not_signed_in"}})


def forbidden_response() -> JSONResponse:
    return JSONResponse(status_code=403, content={"detail": {"error": "forbidden"}})


def invalid_credentials_response() -> JSONResponse:
    return JSONResponse(status_code=401, content={"detail": {"error": "invalid_credentials"}})


def too_many_attempts_response(retry_after_seconds: int) -> JSONResponse:
    return JSONResponse(status_code=429, headers={"Retry-After": str(retry_after_seconds)},
                        content={"detail": {"error": "too_many_attempts", "retry_after_seconds": retry_after_seconds}})


# --- endpoints ----------------------------------------------------------------------------

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginBody(BaseModel):
    email: StrictStr
    password: StrictStr


@router.post("/login")
def login(body: LoginBody, response: Response) -> dict[str, str | None]:
    # The count must commit, so refusals are raised after the transaction (login-limit.md §4.1).
    with transaction() as s:
        result = sign_in(s, body.email, body.password)
        if result.user is not None:
            token = create_session(s, result.user)
            user = SignedInUser.from_row(result.user)
    if result.locked_for_seconds is not None:
        raise TooManyAttempts(result.locked_for_seconds)
    if result.user is None:
        raise InvalidCredentials()
    response.set_cookie(
        settings.SESSION_COOKIE_NAME,
        token,
        max_age=settings.SESSION_HOURS * 3600,
        httponly=True,
        samesite="lax",
        secure=settings.session_cookie_secure(),
        path="/",
    )
    return user.as_json()


@router.post("/logout", status_code=204, response_class=Response)
def logout(token: SessionCookie = None) -> Response:
    if token:
        with transaction() as s:
            end_session(s, token)
    response = Response(status_code=204)
    response.delete_cookie(settings.SESSION_COOKIE_NAME, path="/")
    return response


@router.get("/me")
def me(user: CurrentUser) -> dict[str, str | None]:
    return user.as_json()
