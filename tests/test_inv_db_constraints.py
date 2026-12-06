"""INV-8 and INV-10 (docs/backend-design.md §2): try to break each rule where it is enforced.

Both rules are enforced in PostgreSQL, so these tests go around the API and write to the tables
directly, the way a buggy agent, a migration or a manual fix could. Each refused write must change
nothing. INV-10 is also tried through the API, which normalizes skills before they reach the table.
"""
from __future__ import annotations

import uuid
from datetime import UTC, datetime
from fractions import Fraction

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from jobsboard.api import app
from jobsboard.db.engine import transaction

W_REQ, W_PREF = Fraction("0.7"), Fraction("0.3")


def _posting(recruiter: TestClient, required: list[str], preferred: list[str]):
    return recruiter.post("/postings", json={
        "title": f"INV check {uuid.uuid4().hex[:6]}", "description": "x", "level": "Mid",
        "location": "NY", "office_id": "us-nyc",
        "required_skills": required, "preferred_skills": preferred,
    })


@pytest.fixture
def scored_application(sign_in) -> tuple[str, int]:
    """A scored application at Applied; returns its id and its stored fit score."""
    from conftest import TEST_PASSWORD
    from jobsboard.auth.admin import add_user, get_user_by_email
    from jobsboard.auth.models import Role
    from jobsboard.db.scores import save_score
    from jobsboard.db.stores import SqlApplicationStore
    from jobsboard.scoring import score

    posting_id = _posting(sign_in(TestClient(app)), ["Java"], ["SQL"]).json()["posting_id"]
    email = f"inv8-{uuid.uuid4().hex[:8]}@example.com"
    now = datetime.now(UTC)
    with transaction() as s:
        add_user(s, email, "INV-8 Person", Role.APPLICANT, "us-nyc", TEST_PASSWORD)
        user = get_user_by_email(s, email)
        application_id = SqlApplicationStore(s).create(
            posting_id, user.id, applied_at=now, frozen={"notice_ack_at": now}).application_id
        result = score(["Java"], ["SQL"], ["Java"], w_req=W_REQ, w_pref=W_PREF)
        save_score(s, application_id, result, w_req=W_REQ, w_pref=W_PREF, now=lambda: now)
    return application_id, _fit_score(application_id)


def _fit_score(application_id: str) -> int:
    with transaction() as s:
        return s.execute(text("SELECT fit_score FROM scores WHERE application_id = :a"),
                         {"a": application_id}).scalar_one()


# --- INV-8: a stored fit score is an integer from 0 to 100, and an application has at most one --


@pytest.mark.parametrize("bad", [-1, 101])
def test_inv8_database_refuses_a_fit_score_outside_0_to_100(scored_application, bad) -> None:
    application_id, before = scored_application
    with pytest.raises(IntegrityError, match="ck_scores_fit_score"), transaction() as s:
        s.execute(text("UPDATE scores SET fit_score = :v WHERE application_id = :a"),
                  {"v": bad, "a": application_id})
    assert _fit_score(application_id) == before


def test_inv8_database_refuses_a_second_score_for_one_application(scored_application) -> None:
    application_id, before = scored_application
    with pytest.raises(IntegrityError), transaction() as s:
        # Copy the existing row: every column is valid, only the application id repeats.
        s.execute(text("INSERT INTO scores SELECT * FROM scores WHERE application_id = :a"),
                  {"a": application_id})
    with transaction() as s:
        count = s.execute(text("SELECT count(*) FROM scores WHERE application_id = :a"),
                          {"a": application_id}).scalar_one()
    assert count == 1 and _fit_score(application_id) == before


# --- INV-10: a posting's skills are unique after strip().casefold() ------------------------------


def test_inv10_api_stores_skills_equal_after_casefold_once(sign_in) -> None:
    resp = _posting(sign_in(TestClient(app)), ["Java", " JAVA ", "java"], [])
    assert resp.status_code == 201, resp.text
    posting_id = resp.json()["posting_id"]
    with transaction() as s:
        rows = s.execute(text("SELECT skill, normalized FROM posting_skills WHERE posting_id = :p"),
                         {"p": posting_id}).all()
    assert [tuple(r) for r in rows] == [("Java", "java")]


def test_inv10_api_refuses_a_skill_both_required_and_preferred(sign_in) -> None:
    resp = _posting(sign_in(TestClient(app)), ["Java"], [" JAVA"])
    assert resp.status_code == 422, resp.text
    assert resp.json()["detail"]["error"] == "invalid_posting"
    assert resp.json()["detail"]["field"] == "preferred_skills"


def test_inv10_database_refuses_a_second_row_with_the_same_normalized_skill(sign_in) -> None:
    posting_id = _posting(sign_in(TestClient(app)), ["Java"], []).json()["posting_id"]
    with pytest.raises(IntegrityError), transaction() as s:
        # Different kind and position, so only the (posting_id, normalized) constraint can refuse it.
        s.execute(text("INSERT INTO posting_skills (posting_id, kind, position, skill, normalized) "
                       "VALUES (:p, 'preferred', 0, 'JAVA', 'java')"), {"p": posting_id})
    with transaction() as s:
        count = s.execute(text("SELECT count(*) FROM posting_skills WHERE posting_id = :p"),
                          {"p": posting_id}).scalar_one()
    assert count == 1
