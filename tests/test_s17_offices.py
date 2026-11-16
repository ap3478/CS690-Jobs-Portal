"""Acceptance tests for S-17, offices decide the jurisdiction (docs/design/S-17.md).

Written from AC-28 to AC-30 in backlog/backlog.md before any S-17 code existed. Not built yet, so
each test is skipped with a reason naming its AC. Do not delete or weaken these tests; remove a
skip only when S-17 is built.
"""
from __future__ import annotations

import uuid

import pytest

RECRUITER = "recruiter.us@example.com"


def _posting(sign_in, office_id: str) -> str:
    from fastapi.testclient import TestClient

    from jobsboard.api import app

    recruiter = sign_in(TestClient(app), RECRUITER)
    return recruiter.post("/postings", json={
        "title": f"S-17 check {uuid.uuid4().hex[:6]}", "description": "x", "level": "Mid",
        "location": "anywhere", "office_id": office_id, "required_skills": ["Java"],
    }).json()["posting_id"]


def _apply(client, posting_id: str):
    """Read the notice, then apply acknowledging it (S-17 §4)."""
    notice = client.get(f"/postings/{posting_id}/privacy-notice").json()
    resp = client.post(f"/postings/{posting_id}/applications",
                       json={"notice_acknowledged": True, "notice_version": notice["notice_version"]})
    return notice, resp


# AC-28: Given a US-office employee applies to a posting owned by the London office, When the
# application is created, Then the application's jurisdiction is UK, and the privacy notice shown
# names the London office's legal entity.
@pytest.mark.skip(reason="AC-28: S-17 not built yet")
def test_ac28_us_employee_london_posting_is_uk(sign_in):
    from fastapi.testclient import TestClient

    from jobsboard.api import app

    posting_id = _posting(sign_in, "uk-lon")
    employee = sign_in(TestClient(app), "applicant.us@example.com")
    notice, resp = _apply(employee, posting_id)

    assert resp.status_code == 201
    assert resp.json()["jurisdiction"] == "UK"
    assert notice["controller"]["legal_entity"] == "Example Group UK Limited"
    assert "Example Group UK Limited" in notice["text"]


# AC-29: Given a UK-office employee has an application with jurisdiction UK, When HR moves the
# employee to the US office, Then the existing application's jurisdiction is still UK.
@pytest.mark.skip(reason="AC-29: S-17 not built yet")
def test_ac29_moving_office_keeps_jurisdiction(sign_in):
    from fastapi.testclient import TestClient

    from conftest import TEST_PASSWORD
    from jobsboard.api import app
    from jobsboard.auth.admin import add_user, move_office
    from jobsboard.auth.models import Role
    from jobsboard.db.engine import transaction

    email = f"mover-{uuid.uuid4().hex[:8]}@example.com"
    with transaction() as s:
        add_user(s, email, "Mover Employee", Role.APPLICANT, "uk-lon", TEST_PASSWORD)
    posting_id = _posting(sign_in, "uk-lon")
    employee = sign_in(TestClient(app), email)
    _, resp = _apply(employee, posting_id)
    application_id = resp.json()["application_id"]
    assert resp.json()["jurisdiction"] == "UK"

    with transaction() as s:
        move_office(s, email, "us-nyc")  # HR moves the employee

    shown = sign_in(TestClient(app), RECRUITER).get(f"/applications/{application_id}").json()
    assert shown["jurisdiction"] == "UK"


# AC-30: Given an employee whose office has no country set, When they apply to a US posting, Then
# the application's jurisdiction is EU.
@pytest.mark.skip(reason="AC-30: S-17 not built yet")
def test_ac30_no_country_is_eu(sign_in):
    from fastapi.testclient import TestClient

    from conftest import TEST_PASSWORD
    from jobsboard.api import app
    from jobsboard.auth.admin import add_user, upsert_office
    from jobsboard.auth.models import Role
    from jobsboard.db.engine import transaction

    office_id = f"nc-{uuid.uuid4().hex[:8]}"
    email = f"nocountry-{uuid.uuid4().hex[:8]}@example.com"
    with transaction() as s:
        upsert_office(s, office_id, "Unknown country office", None, "Example Group Inc.")
        add_user(s, email, "Remote Employee", Role.APPLICANT, office_id, TEST_PASSWORD)
    posting_id = _posting(sign_in, "us-nyc")

    _, resp = _apply(sign_in(TestClient(app), email), posting_id)
    assert resp.status_code == 201
    assert resp.json()["jurisdiction"] == "EU"
