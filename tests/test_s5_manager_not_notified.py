"""Acceptance test for S-5, applying does not notify my current manager (docs/design/S-5.md).

Written from AC-10 in backlog/backlog.md before any notification code existed. Not built yet, so
the test is skipped with a reason naming its AC. Do not delete or weaken it; remove the skip only
when S-5 and Herald (AG-8) are built, with Aditya's approval.
"""
from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient


def _run_notifications() -> None:
    """Run every queued notification workflow inline (the worker does this in production)."""
    from sqlalchemy import select

    from jobsboard.db.engine import transaction
    from jobsboard.orchestrator.models import WorkflowRunRow
    from jobsboard.orchestrator.runner import run_inline

    with transaction() as s:
        run_ids = s.execute(select(WorkflowRunRow.id).where(
            WorkflowRunRow.workflow == "notification", WorkflowRunRow.status == "running")).scalars().all()
    for run_id in run_ids:
        run_inline(run_id)


# AC-10: Given an employee whose current manager is M has an account on the board, When the
# employee submits an application, Then M's notifications list shows no entry about the application.
@pytest.mark.skip(reason="AC-10: S-5 and AG-8 Herald not built yet")
def test_ac10_manager_not_notified_on_apply(sign_in):
    from conftest import TEST_PASSWORD, acknowledged
    from jobsboard.api import app
    from jobsboard.auth.admin import add_user
    from jobsboard.auth.models import Role
    from jobsboard.db.engine import transaction

    # The strongest case (S-5 D2): M is the recruiter who creates the posting.
    tag = uuid.uuid4().hex[:8]
    manager_email, employee_email = f"m-{tag}@example.com", f"e-{tag}@example.com"
    with transaction() as s:
        add_user(s, manager_email, "Mo Manager", Role.RECRUITER, "us-nyc", TEST_PASSWORD)
        add_user(s, employee_email, "Ellis Employee", Role.APPLICANT, "us-nyc", TEST_PASSWORD,
                 manager_email=manager_email)
    manager = sign_in(TestClient(app), manager_email)
    title = f"Move check {tag}"
    posting_id = manager.post("/postings", json={
        "title": title, "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["Java"]}).json()["posting_id"]

    employee = sign_in(TestClient(app), employee_email)
    resp = employee.post(f"/postings/{posting_id}/applications", json=acknowledged(employee, posting_id))
    assert resp.status_code == 201
    _run_notifications()

    # The employee is told; the manager is not, though they created the posting.
    mine = employee.get("/me/notifications").json()["notifications"]
    assert any(title in n["text"] for n in mine)
    theirs = manager.get("/me/notifications").json()["notifications"]
    assert not any(title in n["text"] for n in theirs)

    # The usual case: applicant.us reports to manager.us (a hiring manager).
    alex = sign_in(TestClient(app), "applicant.us@example.com")
    alex.post(f"/postings/{posting_id}/applications", json=acknowledged(alex, posting_id))
    _run_notifications()
    hm = sign_in(TestClient(app), "manager.us@example.com").get("/me/notifications").json()["notifications"]
    assert not any(title in n["text"] for n in hm)
