"""S-5 and AG-8 rules (docs/design/S-5.md §4 to §7, AG-8.md §4), added by the build task. The
acceptance test is AC-10 in tests/test_s5_manager_not_notified.py; Herald's contract tests are in
tests/agents/test_ag8_notification.py."""
from __future__ import annotations

import uuid
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from conftest import acknowledged
from jobsboard.api import app
from jobsboard.db.engine import transaction
from jobsboard.db.erasure import ErasureRequestRow
from jobsboard.db.models import ApplicationRow
from jobsboard.notifications import NotificationEventRow
from jobsboard.orchestrator.models import JobRow, WorkflowRunRow
from jobsboard.orchestrator.runner import run_inline

UK = "applicant.uk@example.com"


def _run_notifications() -> None:
    with transaction() as s:
        run_ids = s.execute(select(WorkflowRunRow.id).where(
            WorkflowRunRow.workflow == "notification", WorkflowRunRow.status == "running")).scalars().all()
    for run_id in run_ids:
        run_inline(run_id)


@pytest.fixture
def applied(sign_in):
    recruiter = sign_in(TestClient(app))
    title = f"S-5 rule {uuid.uuid4().hex[:6]}"
    posting_id = recruiter.post("/postings", json={
        "title": title, "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["Java"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), UK)
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    return {"recruiter": recruiter, "applicant": applicant, "title": title, "posting_id": posting_id,
            "application_id": application_id, "sign_in": sign_in}


def _mine(client) -> list[dict]:
    return client.get("/me/notifications").json()["notifications"]


# --- the list (S-5 §4, R2) ----------------------------------------------------------------------


def test_the_list_needs_sign_in_and_shows_only_your_own(applied):
    assert TestClient(app).get("/me/notifications").status_code == 401
    _run_notifications()
    mine = [n for n in _mine(applied["applicant"]) if applied["title"] in n["text"]]
    assert [n["text"] for n in mine] == [f"Your application for {applied['title']} was received."]
    assert set(mine[0]) == {"notification_id", "kind", "text", "created_at"}
    assert isinstance(mine[0]["notification_id"], int) and mine[0]["kind"] == "applied"
    assert datetime.fromisoformat(mine[0]["created_at"]).tzinfo is not None
    theirs = [n for n in _mine(applied["recruiter"]) if applied["title"] in n["text"]]
    assert [(n["kind"], n["text"]) for n in theirs] == [("new_application", f"New application for {applied['title']}.")]
    other = applied["sign_in"](TestClient(app), "applicant.ie@example.com")
    assert not any(applied["title"] in n["text"] for n in _mine(other))


def test_newest_first(applied, sign_in):
    _run_notifications()
    posting2 = applied["recruiter"].post("/postings", json={
        "title": applied["title"] + " two", "description": "x", "level": "Mid", "location": "NY",
        "office_id": "us-nyc", "required_skills": ["Java"]}).json()["posting_id"]
    applied["applicant"].post(f"/postings/{posting2}/applications", json=acknowledged(applied["applicant"], posting2))
    _run_notifications()
    texts = [n["text"] for n in _mine(applied["applicant"]) if applied["title"] in n["text"]]
    assert texts[:2] == [f"Your application for {applied['title']} two was received.",
                         f"Your application for {applied['title']} was received."]


def test_a_user_with_none_gets_an_empty_list(sign_in):
    from conftest import TEST_PASSWORD
    from jobsboard.auth.admin import add_user
    from jobsboard.auth.models import Role

    email = f"quiet-{uuid.uuid4().hex[:8]}@example.com"
    with transaction() as s:
        add_user(s, email, "Quiet", Role.APPLICANT, "us-nyc", TEST_PASSWORD)
    assert sign_in(TestClient(app), email).get("/me/notifications").json() == {"notifications": []}


def test_notifications_about_an_application_being_erased_are_hidden(applied):
    _run_notifications()
    with transaction() as s:
        s.get(ApplicationRow, applied["application_id"]).erasure_requested_at = datetime.now(UTC)
    assert not any(applied["title"] in n["text"] for n in _mine(applied["applicant"]))
    assert not any(applied["title"] in n["text"] for n in _mine(applied["recruiter"]))


# --- emitters (AG-8 §4, D1) ---------------------------------------------------------------------


def test_applying_emits_two_events_with_runs_queued_in_the_same_transaction(applied):
    with transaction() as s:
        events = s.execute(select(NotificationEventRow).where(
            NotificationEventRow.application_id == applied["application_id"])).scalars().all()
        assert sorted(e.kind for e in events) == ["applied", "new_application"]
        for event in events:
            (run,) = s.execute(select(WorkflowRunRow).where(WorkflowRunRow.subject_id == event.id)).scalars().all()
            assert run.workflow == "notification"
            assert s.execute(select(JobRow).where(JobRow.run_id == run.id)).scalar_one() is not None


def test_emit_rejects_an_unknown_kind():
    from jobsboard.notifications import emit

    with pytest.raises(ValueError), transaction() as s:
        emit(s, "not_a_kind", data={})  # stage_changed became a real kind with S-2/S-13


def test_a_refused_upload_tells_the_applicant_once(applied, tmp_path, monkeypatch):
    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    applied["applicant"].post(f"/applications/{applied['application_id']}/documents",
                              files={"file": ("empty.pdf", b"", "application/pdf")})
    run = [r for r in applied["recruiter"].get(f"/applications/{applied['application_id']}/workflow").json()["runs"]
           if r["workflow"] == "document"][-1]
    run_inline(run["run_id"], ctx=fake_context(tmp_path, scanner=FakeScanner.clean()))
    _run_notifications()
    refused = [n for n in _mine(applied["applicant"]) if n["kind"] == "file_refused" and applied["title"] in n["text"]]
    assert [n["text"] for n in refused] == [
        f"Your file empty.pdf for {applied['title']} was refused: file refused: the file is empty."]
    assert not any(n["kind"] == "file_refused" and applied["title"] in n["text"] for n in _mine(applied["recruiter"]))

    from jobsboard.db.documents import documents_of, mark_refused

    with transaction() as s:  # refusing it again emits nothing new
        (doc,) = documents_of(s, applied["application_id"])
        before = s.execute(select(NotificationEventRow).where(
            NotificationEventRow.kind == "file_refused",
            NotificationEventRow.application_id == applied["application_id"])).scalars().all()
        mark_refused(s, doc.id, reason="empty", now=datetime.now(UTC))
        after = s.execute(select(NotificationEventRow).where(
            NotificationEventRow.kind == "file_refused",
            NotificationEventRow.application_id == applied["application_id"])).scalars().all()
    assert len(before) == len(after) == 1


# --- erasure (S-5 R4, D4) -----------------------------------------------------------------------


def test_erasure_done_reaches_the_requester_and_requester_id_is_cleared(applied, tmp_path, monkeypatch):
    from jobsboard.adapters.context import fake_context

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    request_id = applied["applicant"].post(f"/applications/{applied['application_id']}/erasure").json()["request_id"]
    with transaction() as s:
        assert s.get(ErasureRequestRow, request_id).requester_id is not None
        erasure_run = s.execute(select(WorkflowRunRow.id).where(WorkflowRunRow.subject_id == request_id)).scalar_one()
    assert run_inline(erasure_run, ctx=fake_context(tmp_path)) == "done"
    _run_notifications()
    with transaction() as s:
        assert s.get(ErasureRequestRow, request_id).requester_id is None
    texts = [n["text"] for n in _mine(applied["applicant"])]
    assert f"Your erasure request {request_id} is complete." in texts
    assert not any(applied["title"] in t for t in texts)  # the application's notices went with it


def test_a_retention_erasure_emits_nothing(applied, tmp_path, monkeypatch):
    from jobsboard.adapters.context import fake_context
    from jobsboard.erasure import request_erasure

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    view = request_erasure(applied["application_id"], user_id=None, origin="retention",
                           now=lambda: datetime.now(UTC))
    with transaction() as s:
        erasure_run = s.execute(select(WorkflowRunRow.id).where(
            WorkflowRunRow.subject_id == view.request_id)).scalar_one()
    run_inline(erasure_run, ctx=fake_context(tmp_path))
    with transaction() as s:
        assert s.execute(select(NotificationEventRow).where(
            NotificationEventRow.kind == "erasure_done",
            NotificationEventRow.data["request_id"].astext == view.request_id)).first() is None
