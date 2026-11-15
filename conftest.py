"""Test bootstrap (repository root, outside tests/ so no test file changes).

Points the app at the test database and migrates it once per test session, so
`python -m pytest -q` needs no manual steps beyond a filled-in `.env` (see README).
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent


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

    cfg = Config(str(REPO_ROOT / "alembic.ini"))
    cfg.attributes["configure_logger"] = False
    command.upgrade(cfg, "head")
