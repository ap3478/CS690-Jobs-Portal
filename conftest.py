"""Test bootstrap (repository root, outside tests/).

Points the app at the test database, migrates it and loads the seed accounts once per test
session, so `python -m pytest -q` needs no manual steps beyond a filled-in `.env` and the
Docker database (see README). Provides `sign_in` for tests that call recruiter-only
endpoints.
"""
from __future__ import annotations

import os
from collections.abc import Callable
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


@pytest.fixture
def sign_in() -> Callable[..., object]:
    """`sign_in(client, email=RECRUITER)` signs a TestClient in and returns it."""

    def _sign_in(client, email: str = RECRUITER):
        resp = client.post("/auth/login", json={"email": email, "password": TEST_PASSWORD})
        assert resp.status_code == 200, resp.text
        return client

    return _sign_in
