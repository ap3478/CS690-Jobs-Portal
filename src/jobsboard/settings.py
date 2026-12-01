"""Application settings (implementation_plan_v2.md §3.6).

Values come from environment variables, or from a `.env` file at the repository root when a
variable is not set in the environment. Only settings that running code uses live here; named
settings from `backlog/backlog.md` are added when the code that reads them is built, and none
gets a value the team has not agreed.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = REPO_ROOT / ".env"


class SettingsError(RuntimeError):
    """A required setting is missing."""


# Fit-score weights (S-4 §5, A-11): exact fractions, constants, not read from the environment.
W_REQ = Fraction("0.7")
W_PREF = Fraction("0.3")
if W_REQ + W_PREF != 1:
    raise SettingsError(f"W_REQ + W_PREF must be exactly 1, not {W_REQ + W_PREF}")

# Conductor timing (docs/design/architecture.md R2, D3, D5). Engineering constants, not
# business values: a step gets STEP_MAX_ATTEMPTS attempts in total (AC-31), waiting
# STEP_BACKOFF_SECONDS[n] after failed attempt n + 1 before the next one.
STEP_MAX_ATTEMPTS = 3
STEP_BACKOFF_SECONDS: tuple[int, ...] = (10, 60)
# How long a claimed job stays locked to one worker; after that another worker may reclaim
# it (architecture.md §7, a worker that died mid-step). Longer than any step should take.
JOB_LOCK_SECONDS = 300


def read_env_file(path: Path = ENV_FILE) -> dict[str, str]:
    """Parse simple KEY=VALUE lines; blank lines and lines starting with # are skipped."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def get_value(name: str) -> str | None:
    """Return a setting from the environment first, then from `.env`."""
    value = os.environ.get(name)
    if value:
        return value
    return read_env_file().get(name) or None


# Sign-in sessions (Phase 0 step 5). Engineering choices, not business values.
SESSION_COOKIE_NAME = "jobsboard_session"
SESSION_HOURS = 8

# login-limit.md (A-22): 3 failed sign-ins in a row for one address block it for 15 minutes.
LOGIN_MAX_FAILURES = 3
LOGIN_LOCK_MINUTES = 15


def session_cookie_secure() -> bool:
    """Send the session cookie over HTTPS only. Off by default for local http; turn on
    (SESSION_COOKIE_SECURE=true) wherever the app is served over HTTPS."""
    return (get_value("SESSION_COOKIE_SECURE") or "false").strip().lower() in {"1", "true", "yes"}


def seed_password() -> str | None:
    """Shared password for the seeded demo accounts (`python -m jobsboard.seed`)."""
    return get_value("JOBSBOARD_SEED_PASSWORD")


@dataclass(frozen=True)
class StorageSettings:
    """Local disk storage for uploaded files (no cloud storage; decided 2026-11-15).

    `max_bytes` caps all stored files together; the default is 2 GiB.
    `max_file_bytes` caps any single file: `MAX_UPLOAD_MB` MiB, 10 by default (A-12)."""

    directory: Path
    max_bytes: int
    max_file_bytes: int


DEFAULT_STORAGE_MAX_BYTES = 2 * 1024**3
DEFAULT_MAX_UPLOAD_MB = 10  # A-12 (proposal; decided 2026-11-15)


def max_upload_bytes() -> int:
    return int(get_value("MAX_UPLOAD_MB") or DEFAULT_MAX_UPLOAD_MB) * 1024**2


def storage_settings() -> StorageSettings:
    directory = get_value("JOBSBOARD_STORAGE_DIR")
    max_bytes = get_value("JOBSBOARD_STORAGE_MAX_BYTES")
    return StorageSettings(
        directory=Path(directory) if directory else REPO_ROOT / "var" / "storage",
        max_bytes=int(max_bytes) if max_bytes else DEFAULT_STORAGE_MAX_BYTES,
        max_file_bytes=max_upload_bytes(),
    )


@dataclass(frozen=True)
class ClamdSettings:
    host: str
    port: int
    timeout_seconds: float


def clamd_settings() -> ClamdSettings:
    """ClamAV daemon address; the defaults are clamd's standard local TCP address."""
    return ClamdSettings(
        host=get_value("CLAMD_HOST") or "127.0.0.1",
        port=int(get_value("CLAMD_PORT") or 3310),
        timeout_seconds=float(get_value("CLAMD_TIMEOUT_SECONDS") or 30),
    )


# Retention after a posting closes, per jurisdiction (A-15, answers Q-10; AG-4 R7, S-17 R4).
RETENTION_DAYS = {"UK": 180, "EU": 180, "OTHER": 180}

# S-2 D1 (A-19): the label an applicant sees for each stage. Covers every stage (a test checks it).
APPLICANT_STAGE_LABELS = {
    "Applied": "Received",
    "Screened": "Under review",
    "Interview": "Interviewing",
    "Offer": "Offer stage",
    "Rejected": "Not progressing",
    "Withdrawn": "Withdrawn",  # S-10 (A-21)
}

# S-12 D2: the longest fit explanation, in words (AG-7 R2, R3).
EXPLANATION_MAX_WORDS = 60

# Erasure (S-9 D1, D7, D8; AG-9).
ERASURE_MAX_MINUTES = 5
ERASURE_RETRY_MINUTES = 10
RETENTION_CHECK_SECONDS = 3600


def erasure_hash_key() -> bytes:
    """The secret key for S-9's keyed hashes (D2). From the environment or `.env` only; never
    committed. Missing → SettingsError, so nothing is stored."""
    value = get_value("ERASURE_HASH_KEY")
    if not value:
        raise SettingsError("ERASURE_HASH_KEY is not set (see .env.example)")
    return value.encode("utf-8")


# LLM providers (AG-4 R8). Each entry: {"name": str, "uk_eu_approved": bool}. None is configured,
# and none may be marked uk_eu_approved until Q-13 is answered (stop and ask before changing it).
LLM_PROVIDERS: list[dict[str, object]] = []


def privacy_contact_email() -> str:
    """The privacy contact named in the notice (S-17 D5)."""
    return get_value("PRIVACY_CONTACT_EMAIL") or "privacy@example.com"


@dataclass(frozen=True)
class MailSettings:
    """Storage alert emails (S-8 R6, A-14). No ALERT_EMAIL_TO means no email is sent. Locally
    Docker Compose points SMTP at Mailpit; for real delivery set a real server in .env."""

    alert_to: str | None
    host: str
    port: int
    user: str | None
    password: str | None
    sender: str
    starttls: bool
    warn_percent: int


def mail_settings() -> MailSettings:
    return MailSettings(
        alert_to=get_value("ALERT_EMAIL_TO"),
        host=get_value("SMTP_HOST") or "localhost",
        port=int(get_value("SMTP_PORT") or 1025),
        user=get_value("SMTP_USER"),
        password=get_value("SMTP_PASSWORD"),
        sender=get_value("SMTP_FROM") or "jobsboard@example.com",
        starttls=(get_value("SMTP_STARTTLS") or "false").strip().lower() in {"1", "true", "yes"},
        warn_percent=int(get_value("STORAGE_WARN_PERCENT") or 80),
    )


@dataclass(frozen=True)
class Settings:
    database_url: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    database_url = get_value("JOBSBOARD_DATABASE_URL")
    if not database_url:
        raise SettingsError(
            "JOBSBOARD_DATABASE_URL is not set. Copy .env.example to .env and fill it in "
            "(see README: Database setup)."
        )
    return Settings(database_url=database_url)


# Agent health for the support admin pane (backend-design.md §3.4, E9). Defaults approved by X on
# 2026-12-01 (ledger entry 91); each can be set in the environment.
@dataclass(frozen=True)
class HealthSettings:
    window_minutes: int
    down_after_failures: int
    degraded_failure_rate: float
    max_queue_wait_seconds: int
    ping_timeout_seconds: float


def health_settings() -> HealthSettings:
    return HealthSettings(
        window_minutes=int(get_value("HEALTH_WINDOW_MINUTES") or 60),
        down_after_failures=int(get_value("HEALTH_DOWN_AFTER_FAILURES") or 5),
        degraded_failure_rate=float(get_value("HEALTH_DEGRADED_FAILURE_RATE") or 0.2),
        max_queue_wait_seconds=int(get_value("HEALTH_MAX_QUEUE_WAIT_SECONDS") or 300),
        ping_timeout_seconds=float(get_value("HEALTH_PING_TIMEOUT_SECONDS") or 2),
    )
