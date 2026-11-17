"""Portal request checks (portal.md §4.3, §4.7): who is signed in, CSRF tokens, safe `next` paths,
and the response headers."""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets

from starlette.requests import Request

from jobsboard import settings
from jobsboard.auth.service import user_for_token
from jobsboard.auth.web import SignedInUser
from jobsboard.db.engine import transaction

LOGIN_CSRF_COOKIE = "jobsboard_csrf"
LOGIN_CSRF_SECONDS = 3600
_TOKEN = re.compile(r"^[0-9a-f]{64}$")

PORTAL_PREFIXES = ("/login", "/logout", "/jobs", "/my", "/notifications", "/recruiter", "/manager", "/static")

PAGE_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
}


def is_portal_path(path: str) -> bool:
    return path == "/" or any(path == p or path.startswith(p + "/") for p in PORTAL_PREFIXES)


def session_token(request: Request) -> str | None:
    return request.cookies.get(settings.SESSION_COOKIE_NAME) or None


def signed_in_user(request: Request) -> SignedInUser | None:
    token = session_token(request)
    if not token:
        return None
    with transaction() as s:
        row = user_for_token(s, token)
        return SignedInUser.from_row(row) if row is not None else None


def csrf_for_session(token: str) -> str:
    """D6: HMAC-SHA256 keyed by the raw session token, so it needs no stored state."""
    return hmac.new(token.encode(), b"csrf", hashlib.sha256).hexdigest()


def csrf_ok(request: Request, sent: object) -> bool:
    token = session_token(request)
    return bool(token) and isinstance(sent, str) and hmac.compare_digest(sent, csrf_for_session(token))


def login_csrf(request: Request) -> str:
    """The login form's double-submit token: the cookie's, if well-formed (two tabs share it), else new."""
    current = request.cookies.get(LOGIN_CSRF_COOKIE, "")
    return current if _TOKEN.match(current) else secrets.token_hex(32)


def login_csrf_ok(request: Request, sent: object) -> bool:
    cookie = request.cookies.get(LOGIN_CSRF_COOKIE, "")
    return bool(_TOKEN.match(cookie)) and isinstance(sent, str) and hmac.compare_digest(sent, cookie)


def safe_next(value: object) -> str | None:
    """§4.3: only a path on this site: one leading '/', not '//' or '/\\', no control characters."""
    if not isinstance(value, str) or not value.startswith("/") or value[1:2] in ("/", "\\"):
        return None
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in value) or len(value) > 2000:
        return None
    return value
