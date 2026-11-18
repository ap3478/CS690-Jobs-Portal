"""Test bootstrap (repository root, outside tests/).

Points the app at the test database, migrates it and loads the seed accounts once per test
session, so `python -m pytest -q` needs no manual steps beyond a filled-in `.env` and the
Docker database (see README). Provides `sign_in` for tests that call recruiter-only
endpoints.
"""
from __future__ import annotations

import os
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent

# The seeded accounts' password in the test database only (never the .env value).
TEST_PASSWORD = "test-password-for-seed-accounts"
RECRUITER = "recruiter.us@example.com"


def _test_database_url() -> str:
    from jobsboard.settings import get_value

    url = get_value("JOBSBOARD_TEST_DATABASE_URL")
    if not url:
        raise pytest.UsageError(
            "JOBSBOARD_TEST_DATABASE_URL is not set. Copy .env.example to .env and fill it in "
            "(see README: Database setup)."
        )
    return url


def pytest_configure(config: pytest.Config) -> None:
    # Set before the app reads its settings, so tests never touch the development database.
    os.environ["JOBSBOARD_DATABASE_URL"] = _test_database_url()
    # A fixed key for tests only (S-9 D2); the real one lives in the developer's .env.
    os.environ["ERASURE_HASH_KEY"] = "test-only-erasure-hash-key"


@pytest.fixture(scope="session", autouse=True)
def _migrated_test_database() -> None:
    from alembic import command
    from alembic.config import Config

    from jobsboard.auth.admin import set_password
    from jobsboard.db.engine import transaction
    from jobsboard.seed import USERS, seed

    cfg = Config(str(REPO_ROOT / "alembic.ini"))
    cfg.attributes["configure_logger"] = False
    command.upgrade(cfg, "head")

    with transaction() as s:
        seed(s, TEST_PASSWORD)
        for email, *_ in USERS:  # in case an earlier run left a different password
            set_password(s, email, TEST_PASSWORD)


def acknowledged(client, posting_id: str) -> dict:
    """The apply body for `client`: read the current privacy notice and acknowledge it (S-17 §4)."""
    notice = client.get(f"/postings/{posting_id}/privacy-notice").json()
    return {"notice_acknowledged": True, "notice_version": notice["notice_version"]}


@pytest.fixture
def sign_in() -> Callable[..., object]:
    """`sign_in(client, email=RECRUITER)` signs a TestClient in and returns it."""

    def _sign_in(client, email: str = RECRUITER):
        resp = client.post("/auth/login", json={"email": email, "password": TEST_PASSWORD})
        assert resp.status_code == 200, resp.text
        return client

    return _sign_in


@pytest.fixture
def new_application() -> Callable[..., tuple[str, str]]:
    """`new_application(applicant_email="applicant.us@example.com")` creates a real posting and one
    application to it, straight through the stores (fast; no HTTP). Returns
    `(posting_id, application_id)`. Since S-7 an application needs a real posting and applicant."""
    from datetime import UTC, datetime

    from jobsboard.auth.admin import get_user_by_email
    from jobsboard.compliance.notice import PROFILE_VERSION
    from jobsboard.db.engine import transaction
    from jobsboard.db.postings import create_posting
    from jobsboard.db.stores import SqlApplicationStore
    from jobsboard.postings import make_draft

    def _new(applicant_email: str = "applicant.us@example.com") -> tuple[str, str]:
        with transaction() as s:
            recruiter = get_user_by_email(s, RECRUITER)
            applicant = get_user_by_email(s, applicant_email)
            draft = make_draft("Test posting", "For tests.", "Mid", "New York", "us-nyc", ["Java"], [])
            posting = create_posting(s, draft, recruiter.id, now=lambda: datetime.now(UTC))
            # A real application carries its privacy-notice acknowledgement (S-17); Warden needs it.
            application = SqlApplicationStore(s).create(posting["posting_id"], applicant.id, frozen={
                "compliance_profile_version": PROFILE_VERSION, "notice_version": f"{PROFILE_VERSION}:test",
                "notice_ack_at": datetime.now(UTC), "lawful_basis": "legitimate_interests"})
            return posting["posting_id"], application.application_id

    return _new


# --- agent contract tests (tests/agents/) -----------------------------------------------------


@pytest.fixture
def ctx(tmp_path):
    """A test AgentContext: local-disk storage in a temporary folder and the EICAR-aware fake
    scanner (AG-2 §9)."""
    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context

    return fake_context(tmp_path, scanner=FakeScanner.eicar_aware())


@pytest.fixture
def received(ctx, new_application) -> Callable[..., str]:
    """`received(content, filename="resume.docx")` -> document_id of a document as the portal
    leaves it (S-8 §4: row `received`, bytes in `uploads/`)."""
    import hashlib
    import io
    import uuid
    from datetime import UTC, datetime

    from jobsboard.db.documents import create_document
    from jobsboard.db.engine import transaction

    def _received(content: bytes, filename: str = "resume.docx") -> str:
        _, application_id = new_application()
        document_id = uuid.uuid4().hex
        key = f"uploads/{application_id}/{document_id}"
        ctx.storage.put(key, io.BytesIO(content))
        with transaction() as s:
            create_document(
                s, document_id=document_id, application_id=application_id, filename=filename,
                declared_content_type=None, upload_key=key, size=len(content),
                sha256=hashlib.sha256(content).hexdigest(), uploaded_at=datetime.now(UTC),
            )
        return document_id

    return _received


@pytest.fixture(autouse=True)
def _no_sign_in_locks() -> Iterator[None]:
    """login-limit.md §9 (approved by Aditya 2026-11-17): tests use wrong passwords on purpose for
    the same seed accounts, so failed sign-in counts are emptied before and after each test."""
    from sqlalchemy import delete

    from jobsboard.auth.models import LoginAttemptRow
    from jobsboard.db.engine import transaction

    def clear() -> None:
        with transaction() as s:
            s.execute(delete(LoginAttemptRow))

    clear()
    yield
    clear()
