"""S-2 and S-13 rules (docs/design/S-2.md, S-13.md §4 to §7), added by the build task. Acceptance
tests: AC-5 in tests/test_s2_applicant_status.py, AC-19 in tests/test_s13_rejection_notice.py; Herald's
stage_changed tests in tests/agents/test_ag8_notification.py."""
from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from conftest import TEST_PASSWORD, acknowledged
from jobsboard import settings
from jobsboard.api import app
from jobsboard.auth.admin import add_user
from jobsboard.auth.models import Role
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.notifications import NotificationEventRow
from jobsboard.orchestrator.models import WorkflowRunRow
from jobsboard.orchestrator.runner import run_inline
from jobsboard.pipeline import Stage


def _run_notifications() -> None:
    with transaction() as s:
        run_ids = s.execute(select(WorkflowRunRow.id).where(
            WorkflowRunRow.workflow == "notification", WorkflowRunRow.status == "running")).scalars().all()
    for run_id in run_ids:
        run_inline(run_id)


def _setup(sign_in, recruiter_email: str = "recruiter.us@example.com",
           applicant_email: str = "applicant.uk@example.com"):
    recruiter = sign_in(TestClient(app), recruiter_email)
    title = f"S-13 rule {uuid.uuid4().hex[:6]}"
    posting_id = recruiter.post("/postings", json={
        "title": title, "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["Java"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), applicant_email)
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    return recruiter, applicant, application_id, title


def _entry(applicant, application_id: str) -> dict:
    (entry,) = [a for a in applicant.get("/me/applications").json()["applications"]
                if a["application_id"] == application_id]
    return entry


def _move(recruiter, application_id: str, *stages: str):
    resp = None
    for stage in stages:
        resp = recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": stage})
    return resp


def test_every_stage_has_a_label():
    assert set(settings.APPLICANT_STAGE_LABELS) == {s.value for s in Stage}


def test_a_new_application_shows_received_with_no_rejection_fields(sign_in):
    _, applicant, application_id, _ = _setup(sign_in)
    entry = _entry(applicant, application_id)
    assert (entry["status"], entry["last_stage_reached"], entry["feedback_contact"]) == ("Received", None, None)


def test_rejected_straight_from_applied_shows_received(sign_in):
    recruiter, applicant, application_id, _ = _setup(sign_in)
    _move(recruiter, application_id, "Rejected")
    entry = _entry(applicant, application_id)
    assert (entry["status"], entry["last_stage_reached"]) == ("Not progressing", "Received")


def test_a_rejection_from_before_this_build_still_shows_the_contact(sign_in):
    recruiter, applicant, application_id, _ = _setup(sign_in)
    _move(recruiter, application_id, "Rejected")
    with transaction() as s:  # as if rejected before migration 0016
        s.get(ApplicationRow, application_id).stage_before_rejection = None
    entry = _entry(applicant, application_id)
    assert entry["last_stage_reached"] is None
    assert entry["feedback_contact"] == {"display_name": "Riley Recruiter", "email": "recruiter.us@example.com"}


def test_a_recruiter_who_is_the_applicants_manager_is_still_named(sign_in):
    tag = uuid.uuid4().hex[:8]
    boss, worker = f"boss13-{tag}@example.com", f"worker13-{tag}@example.com"
    with transaction() as s:
        add_user(s, boss, "Bo Boss", Role.RECRUITER, "us-nyc", TEST_PASSWORD)
        add_user(s, worker, "Wren Worker", Role.APPLICANT, "us-nyc", TEST_PASSWORD, manager_email=boss)
    recruiter, applicant, application_id, title = _setup(sign_in, boss, worker)
    _move(recruiter, application_id, "Screened", "Rejected")
    _run_notifications()
    assert _entry(applicant, application_id)["feedback_contact"] == {"display_name": "Bo Boss", "email": boss}
    mine = [n["text"] for n in applicant.get("/me/notifications").json()["notifications"]]
    assert any("For feedback, contact Bo Boss" in t for t in mine)
    theirs = [n["text"] for n in recruiter.get("/me/notifications").json()["notifications"]]
    assert not any(title in t for t in theirs)  # S-5: the manager hears nothing about it


@pytest.mark.parametrize("path", [("Screened", "Interview", "Offer", "Rejected"), ("Rejected", "Rejected")])
def test_refused_moves_send_no_notice(sign_in, path):
    recruiter, _, application_id, _ = _setup(sign_in)
    *allowed, refused = path
    _move(recruiter, application_id, *allowed)
    with transaction() as s:
        before = len(s.execute(select(NotificationEventRow).where(
            NotificationEventRow.application_id == application_id,
            NotificationEventRow.kind == "stage_changed")).scalars().all())
    assert _move(recruiter, application_id, refused).status_code == 409
    with transaction() as s:
        after = len(s.execute(select(NotificationEventRow).where(
            NotificationEventRow.application_id == application_id,
            NotificationEventRow.kind == "stage_changed")).scalars().all())
    assert after == before == len(allowed)


def test_stage_before_rejection_is_never_returned(sign_in):
    recruiter, _, application_id, _ = _setup(sign_in)
    moved = _move(recruiter, application_id, "Screened", "Rejected")
    assert "stage_before_rejection" not in moved.json()
    assert "stage_before_rejection" not in recruiter.get(f"/applications/{application_id}").json()
