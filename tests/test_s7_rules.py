"""S-7 rules (docs/design/S-7.md §4, §6, §7), added by the build task as §9 asks. The acceptance
test is in tests/test_s7_apply.py."""
from __future__ import annotations

import json
import threading
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from conftest import acknowledged
from jobsboard.api import app, get_clock
from jobsboard.applications import AlreadyApplied, apply
from jobsboard.auth.admin import get_user_by_email
from jobsboard.db.engine import transaction

RECRUITER = "recruiter.us@example.com"
ALEX = "applicant.us@example.com"
SAM = "applicant.uk@example.com"
JOB = {"title": "Analyst", "description": "Reporting.", "level": "Mid", "location": "New York",
       "office_id": "us-nyc", "required_skills": ["SQL"]}


@pytest.fixture
def recruiter(sign_in) -> TestClient:
    return sign_in(TestClient(app), RECRUITER)


@pytest.fixture
def alex(sign_in) -> TestClient:
    return sign_in(TestClient(app), ALEX)


def _posting(recruiter: TestClient, title: str = "Analyst") -> str:
    return recruiter.post("/postings", json={**JOB, "title": title}).json()["posting_id"]


def _apply(client: TestClient, posting_id: str):
    """Apply with the current privacy notice acknowledged (S-17)."""
    return client.post(f"/postings/{posting_id}/applications", json=acknowledged(client, posting_id))


def _user_id(email: str) -> str:
    with transaction() as s:
        return get_user_by_email(s, email).id


# --- R1 identity, D2 who may apply, R7 check order ------------------------------------------


def test_the_applicant_is_the_signed_in_user_and_the_body_is_ignored(recruiter, alex):
    posting_id = _posting(recruiter)
    resp = alex.post(f"/postings/{posting_id}/applications", json={
        **acknowledged(alex, posting_id),  # S-17
        "applicant_id": _user_id(SAM), "posting_id": "something-else",
    })
    assert resp.status_code == 201
    body = resp.json()
    assert (body["applicant_id"], body["posting_id"], body["stage"]) == (_user_id(ALEX), posting_id, "Applied")
    assert set(body) == {"application_id", "posting_id", "applicant_id", "stage", "applied_at", "jurisdiction"}  # S-17
    assert "location" not in resp.headers


def test_a_json_body_without_content_type_is_accepted(recruiter, alex):
    posting_id = _posting(recruiter)
    resp = alex.post(f"/postings/{posting_id}/applications",
                     content=json.dumps(acknowledged(alex, posting_id)).encode())  # S-17: the body now matters
    assert resp.status_code == 201


@pytest.mark.parametrize("raw", [b"[1, 2]", b"not json", b'"text"'])
def test_a_body_that_is_not_a_json_object_gets_422_before_the_404(alex, raw):
    resp = alex.post(f"/postings/{uuid.uuid4().hex}/applications", content=raw,
                     headers={"content-type": "application/json"})
    assert resp.status_code == 422
    assert isinstance(resp.json()["detail"], list)  # FastAPI's own shape


def test_only_applicants_may_apply_and_sign_in_comes_first(recruiter, sign_in):
    unknown = f"/postings/{uuid.uuid4().hex}/applications"
    assert TestClient(app).post(unknown).json() == {"detail": {"error": "not_signed_in"}}
    for email in (RECRUITER, "manager.us@example.com"):
        resp = sign_in(TestClient(app), email).post(unknown)
        assert (resp.status_code, resp.json()) == (403, {"detail": {"error": "forbidden"}})


@pytest.mark.parametrize("posting_id", [uuid.uuid4().hex, "not-a-uuid"])
def test_unknown_or_malformed_posting_is_404(alex, posting_id):
    resp = alex.post(f"/postings/{posting_id}/applications")
    assert resp.status_code == 404
    assert resp.json() == {"detail": {"error": "posting_not_found", "posting_id": posting_id}}


# --- R2 open posting, R3 once, R7 already_applied before posting_closed ----------------------


def test_a_closed_posting_refuses_new_applications(recruiter, alex):
    posting_id = _posting(recruiter)
    recruiter.post(f"/postings/{posting_id}/close")
    resp = _apply(alex, posting_id)
    assert (resp.status_code, resp.json()) == (409, {"detail": {"error": "posting_closed", "posting_id": posting_id}})


def test_applying_twice_names_the_first_application(recruiter, alex):
    posting_id = _posting(recruiter)
    first = _apply(alex, posting_id).json()["application_id"]
    again = _apply(alex, posting_id)
    assert (again.status_code, again.json()) == (409, {"detail": {
        "error": "already_applied", "posting_id": posting_id, "application_id": first}})


def test_already_applied_wins_over_posting_closed(recruiter, alex):
    posting_id = _posting(recruiter)
    _apply(alex, posting_id)
    recruiter.post(f"/postings/{posting_id}/close")
    assert _apply(alex, posting_id).json()["detail"]["error"] == "already_applied"


def test_no_second_application_even_after_rejected(recruiter, alex):
    posting_id = _posting(recruiter)
    app_id = _apply(alex, posting_id).json()["application_id"]
    assert recruiter.post(f"/applications/{app_id}/stage", json={"to_stage": "Rejected"}).status_code == 200
    assert _apply(alex, posting_id).status_code == 409


def test_another_employee_may_apply_to_the_same_posting(recruiter, alex, sign_in):
    posting_id = _posting(recruiter)
    assert _apply(alex, posting_id).status_code == 201
    sam = sign_in(TestClient(app), SAM)
    assert _apply(sam, posting_id).status_code == 201


# --- R4 start, R6 race ------------------------------------------------------------------------


def test_a_new_application_is_in_the_pipeline_under_applied(recruiter, alex):
    posting_id = _posting(recruiter)
    app_id = _apply(alex, posting_id).json()["application_id"]
    assert app_id in recruiter.get(f"/postings/{posting_id}/pipeline").json()["stages"]["Applied"]


def test_two_requests_at_once_create_one_application(recruiter, alex):
    """R6: request A has inserted but not committed when request B arrives. B waits on the unique
    constraint, then is refused and names A's application."""
    posting_id, alex_id = _posting(recruiter), _user_id(ALEX)
    version = acknowledged(alex, posting_id)["notice_version"]  # S-17
    now = lambda: datetime.now(UTC)  # noqa: E731
    outcome: dict[str, object] = {}

    def request_b() -> None:
        try:
            with transaction() as s:
                apply(s, posting_id, alex_id, now=now, notice_acknowledged=True, notice_version=version)
            outcome["b"] = "created"
        except AlreadyApplied as exc:
            outcome["b"] = exc.application_id

    with transaction() as s:
        a = apply(s, posting_id, alex_id, now=now, notice_acknowledged=True,
                  notice_version=version)  # A: inserted, not yet committed
        b = threading.Thread(target=request_b)
        b.start()
        b.join(timeout=1.0)
        assert b.is_alive()  # B is waiting for A
    b.join(timeout=10)
    assert outcome["b"] == a.application_id


# --- R5 list, D5 order ------------------------------------------------------------------------


def test_my_applications_lists_only_mine_newest_first_including_closed(recruiter, alex, sign_in):
    t = {"now": datetime(2026, 11, 16, 9, 0, tzinfo=UTC)}
    app.dependency_overrides[get_clock] = lambda: (lambda: t["now"])
    try:
        older, newer = _posting(recruiter, "Older posting"), _posting(recruiter, "Newer posting")
        _apply(alex, older)
        t["now"] += timedelta(hours=1)
        _apply(alex, newer)
        sam = sign_in(TestClient(app), SAM)
        _apply(sam, older)
        recruiter.post(f"/postings/{older}/close")
    finally:
        app.dependency_overrides.pop(get_clock, None)

    mine = alex.get("/me/applications").json()["applications"]
    ours = [a for a in mine if a["posting_id"] in (older, newer)]
    assert [(a["posting_id"], a["posting_title"]) for a in ours] == [(newer, "Newer posting"), (older, "Older posting")]
    assert ours[0]["applied_at"] == "2026-11-16T10:00:00+00:00"
    assert set(ours[0]) == {"application_id", "posting_id", "posting_title", "applied_at",
                            "status", "last_stage_reached", "feedback_contact"}  # S-2, S-13
    sams = [a["posting_id"] for a in sign_in(TestClient(app), SAM).get("/me/applications").json()["applications"]]
    assert older in sams and newer not in sams


def test_my_applications_needs_sign_in_and_is_empty_for_a_recruiter(recruiter):
    assert TestClient(app).get("/me/applications").status_code == 401
    assert recruiter.get("/me/applications").json() == {"applications": []}
