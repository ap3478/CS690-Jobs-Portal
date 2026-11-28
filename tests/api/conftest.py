"""Fixtures for the API acceptance tests (tests/api/).

Every test drives the API over HTTP with FastAPI's TestClient against the test database that the
root conftest.py creates, migrates and seeds. Nothing from `jobsboard` or the root conftest is
imported at module level: each import happens inside a fixture, so that against a commit where
the API or an endpoint does not exist each test fails on its own instead of breaking collection.
"""
from __future__ import annotations

import uuid
from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

RECRUITER_EMAIL = "recruiter.us@example.com"
APPLICANT_US = "applicant.us@example.com"

def _login(client: TestClient, email: str, password: str) -> TestClient:
    resp = client.post("/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return client


@pytest.fixture
def api():
    """The FastAPI app, imported here so a missing module fails each test, not collection."""
    from jobsboard.api import app

    return app


@pytest.fixture
def test_password() -> str:
    """The seeded accounts' password in the test database (root conftest.py), read lazily.
    tests/api/ is a package (it has __init__.py), so this file is `api.conftest` and
    `conftest` here is the root one."""
    from conftest import TEST_PASSWORD

    return TEST_PASSWORD


@pytest.fixture
def recruiter(api, test_password: str) -> TestClient:
    """A TestClient signed in (E1) as the seeded recruiter recruiter.us."""
    return _login(TestClient(api), RECRUITER_EMAIL, test_password)


@pytest.fixture
def applicant_client(api, test_password: str) -> Callable[[str], TestClient]:
    """`applicant_client(email)` -> a TestClient signed in (E1) as that applicant."""

    def _client(email: str = APPLICANT_US) -> TestClient:
        return _login(TestClient(api), email, test_password)

    return _client


@pytest.fixture
def posting(recruiter: TestClient) -> Callable[..., str]:
    """`posting(required_skills)` -> posting_id of a new, unique posting created by the recruiter
    over E2. Each test gets its own posting, so tests are isolated."""

    def _posting(required_skills: list[str] | None = None) -> str:
        resp = recruiter.post("/postings", json={
            "title": f"API test {uuid.uuid4().hex[:8]}",
            "description": "Posting for tests/api.",
            "level": "Mid",
            "location": "New York",
            "office_id": "us-nyc",
            "required_skills": list(required_skills or []),
            "preferred_skills": [],
        })
        assert resp.status_code == 201, resp.text
        return resp.json()["posting_id"]

    return _posting


@pytest.fixture
def apply() -> Callable[[TestClient, str], str]:
    """`apply(applicant, posting_id)` -> application_id. The applicant reads the privacy notice
    (E3) and applies acknowledging its version (E4)."""

    def _apply(applicant: TestClient, posting_id: str) -> str:
        notice = applicant.get(f"/postings/{posting_id}/privacy-notice")
        assert notice.status_code == 200, notice.text
        resp = applicant.post(f"/postings/{posting_id}/applications", json={
            "notice_acknowledged": True, "notice_version": notice.json()["notice_version"],
        })
        assert resp.status_code == 201, resp.text
        assert resp.json()["stage"] == "Applied"  # INV-2
        return resp.json()["application_id"]

    return _apply


@pytest.fixture
def new_applicant(applicant_client, test_password: str) -> Callable[[], TestClient]:
    """`new_applicant()` -> a TestClient signed in as a freshly created applicant (us-nyc).

    One application per applicant per posting is enforced (INV-6), and S-3 needs several
    applicants per posting, so each call adds a unique account. Accounts are created by an admin
    tool, not an endpoint, so this is setup done straight in the test database."""

    def _new() -> TestClient:
        from jobsboard.auth.admin import add_user
        from jobsboard.auth.models import Role
        from jobsboard.db.engine import transaction

        email = f"api-applicant-{uuid.uuid4().hex[:12]}@example.com"
        with transaction() as s:
            add_user(s, email, "API test applicant", Role.APPLICANT, "us-nyc", test_password)
        return applicant_client(email)

    return _new


@pytest.fixture
def scored() -> Callable[..., None]:
    """`scored(application_id, fit_score, matched_required, missing_required)` stores a fit score.

    Why this bypasses HTTP: no endpoint writes a score (S-4 D3: only the Gauge worker agent does),
    so giving an application a score is test *setup* (the AC's Given), written straight into the
    test database with the same store function Gauge uses. The thing under test, the ranked list,
    is still read over HTTP (E7)."""

    def _scored(application_id: str, fit_score: int, matched_required: list[str],
                missing_required: list[str]) -> None:
        from datetime import UTC, datetime
        from fractions import Fraction

        from jobsboard.db.engine import transaction
        from jobsboard.db.scores import save_score
        from jobsboard.scoring import Score

        score = Score(
            fit_score=fit_score,
            matched_required=tuple(matched_required),
            missing_required=tuple(missing_required),
            matched_preferred=(),
            missing_preferred=(),
            meets_minimum=not missing_required,  # INV-12
        )
        with transaction() as s:
            save_score(s, application_id, score, w_req=Fraction("0.7"), w_pref=Fraction("0.3"),
                       now=lambda: datetime.now(UTC))

    return _scored


@pytest.fixture
def pipeline(recruiter: TestClient) -> Callable[[str], dict]:
    """`pipeline(posting_id)` -> the `stages` dict of E6, read as the recruiter."""

    def _pipeline(posting_id: str) -> dict:
        resp = recruiter.get(f"/postings/{posting_id}/pipeline")
        assert resp.status_code == 200, resp.text
        return resp.json()["stages"]

    return _pipeline
