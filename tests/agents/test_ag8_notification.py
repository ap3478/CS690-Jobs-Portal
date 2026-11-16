"""Contract tests for AG-8 Herald (docs/design/AG-8.md §6, §7), written in the design step before any
notification code existed. Not built yet, so the whole module is skipped with a reason naming AG-8.
Do not delete or weaken these tests; remove the skip only when Herald is built, with Aditya's
approval."""
from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient


def _emit(kind: str, *, application_id=None, user_id=None, data=None) -> str:
    from jobsboard.db.engine import transaction
    from jobsboard.notifications import emit

    with transaction() as s:
        return emit(s, kind, application_id=application_id, user_id=user_id, data=data or {})


def _run(event_id: str):
    from jobsboard.agents.base import AgentContext
    from jobsboard.agents.notification import NotificationAgent, NotificationInput

    return NotificationAgent().run(NotificationInput(event_id=event_id), AgentContext())


def _texts(user_id: str) -> list[str]:
    from sqlalchemy import text

    from jobsboard.db.engine import transaction

    with transaction() as s:
        return list(s.execute(text("SELECT text FROM notifications WHERE user_id = :u ORDER BY id"),
                              {"u": user_id}).scalars())


def _user(email: str) -> str:
    from jobsboard.auth.admin import get_user_by_email
    from jobsboard.db.engine import transaction

    with transaction() as s:
        return get_user_by_email(s, email).id


@pytest.fixture
def application(sign_in):
    """`application(email, creator)` -> (application_id, posting title)."""
    from conftest import acknowledged
    from jobsboard.api import app

    def _make(email="applicant.uk@example.com", creator="recruiter.us@example.com"):
        title = f"Herald {uuid.uuid4().hex[:6]}"
        posting_id = sign_in(TestClient(app), creator).post("/postings", json={
            "title": title, "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
            "required_skills": ["Java"]}).json()["posting_id"]
        applicant = sign_in(TestClient(app), email)
        application_id = applicant.post(f"/postings/{posting_id}/applications",
                                        json=acknowledged(applicant, posting_id)).json()["application_id"]
        return application_id, title
    return _make


# --- R1, R3 recipients and texts ----------------------------------------------------------------


def test_applied_tells_the_applicant(application):
    application_id, title = application()
    result = _run(_emit("applied", application_id=application_id, data={"title": title}))
    assert result.status.value == "ok" and result.output.recipients == 1
    assert f"Your application for {title} was received." in _texts(_user("applicant.uk@example.com"))


def test_new_application_tells_the_creator_without_naming_the_applicant(application):
    application_id, title = application()
    _run(_emit("new_application", application_id=application_id, data={"title": title}))
    texts = _texts(_user("recruiter.us@example.com"))
    assert f"New application for {title}." in texts
    assert not any("Sam" in t or "applicant.uk" in t for t in texts)


def test_file_refused_text(application):
    application_id, title = application()
    _run(_emit("file_refused", application_id=application_id,
               data={"title": title, "filename": "cv.docx", "reason": "malware"}))
    assert (f"Your file cv.docx for {title} was refused: file refused: failed security scan."
            in _texts(_user("applicant.uk@example.com")))


def test_erasure_done_tells_the_requester_and_retention_tells_nobody():
    user_id = _user("applicant.ie@example.com")
    request_id = uuid.uuid4().hex
    result = _run(_emit("erasure_done", user_id=user_id, data={"request_id": request_id}))
    assert result.output.recipients == 1
    assert f"Your erasure request {request_id} is complete." in _texts(user_id)
    assert _run(_emit("erasure_done", user_id=None, data={"request_id": uuid.uuid4().hex})).output.recipients == 0


# --- R2 never the manager -----------------------------------------------------------------------


def test_the_applicants_manager_is_never_a_recipient(application):
    from conftest import TEST_PASSWORD
    from jobsboard.auth.admin import add_user
    from jobsboard.auth.models import Role
    from jobsboard.db.engine import transaction

    tag = uuid.uuid4().hex[:8]
    boss, worker = f"boss-{tag}@example.com", f"worker-{tag}@example.com"
    with transaction() as s:
        add_user(s, boss, "Boss", Role.RECRUITER, "us-nyc", TEST_PASSWORD)
        add_user(s, worker, "Worker", Role.APPLICANT, "us-nyc", TEST_PASSWORD, manager_email=boss)
    application_id, title = application(email=worker, creator=boss)
    result = _run(_emit("new_application", application_id=application_id, data={"title": title}))
    assert result.output.recipients == 0
    assert not any(title in t for t in _texts(_user(boss)))


# --- R4 idempotent, R5 gone ---------------------------------------------------------------------


def test_a_rerun_adds_nothing(application):
    application_id, title = application()
    event_id = _emit("applied", application_id=application_id, data={"title": title})
    _run(event_id)
    _run(event_id)
    assert _texts(_user("applicant.uk@example.com")).count(f"Your application for {title} was received.") == 1


def test_notifications_go_with_the_application(application):
    from sqlalchemy import text

    from jobsboard.db.engine import transaction
    from jobsboard.db.models import ApplicationRow

    application_id, title = application()
    _run(_emit("applied", application_id=application_id, data={"title": title}))
    with transaction() as s:
        s.delete(s.get(ApplicationRow, application_id))
    with transaction() as s:
        for table in ("notifications", "notification_events"):
            assert s.execute(text(f"SELECT count(*) FROM {table} WHERE application_id = :a"),
                             {"a": application_id}).scalar_one() == 0, table


# --- stage_changed (S-2, S-13; AG-8 R1, R3), written in the S-2/S-13 design step ------------------

STAGE_CHANGED_SKIP = pytest.mark.skip(reason="AG-8 stage_changed (S-2, S-13) not built yet")


def _move(recruiter, application_id: str, *stages: str) -> None:
    for stage in stages:
        assert recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": stage}).status_code == 200


def _run_notifications() -> None:
    from sqlalchemy import select

    from jobsboard.db.engine import transaction
    from jobsboard.orchestrator.models import WorkflowRunRow
    from jobsboard.orchestrator.runner import run_inline

    with transaction() as s:
        run_ids = s.execute(select(WorkflowRunRow.id).where(
            WorkflowRunRow.workflow == "notification", WorkflowRunRow.status == "running")).scalars().all()
    for run_id in run_ids:
        run_inline(run_id)


@STAGE_CHANGED_SKIP
def test_every_move_tells_the_applicant_the_new_label(application, sign_in):
    from jobsboard.api import app

    application_id, title = application()
    _move(sign_in(TestClient(app)), application_id, "Screened", "Interview", "Offer")
    _run_notifications()
    texts = _texts(_user("applicant.uk@example.com"))
    for label in ("Under review", "Interviewing", "Offer stage"):
        assert f"Your application for {title} is now: {label}." in texts


@STAGE_CHANGED_SKIP
def test_a_rejection_names_the_stage_reached_and_the_contact(application, sign_in):
    from jobsboard.api import app

    application_id, title = application()
    _move(sign_in(TestClient(app)), application_id, "Screened", "Interview", "Rejected")
    _run_notifications()
    expected = (f"Your application for {title} is now: Not progressing. You reached: Interviewing. "
                f"For feedback, contact Riley Recruiter (recruiter.us@example.com).")
    assert expected in _texts(_user("applicant.uk@example.com"))


@STAGE_CHANGED_SKIP
def test_a_stage_change_never_reaches_the_applicants_manager(application, sign_in):
    from jobsboard.api import app

    application_id, title = application(email="applicant.us@example.com")  # reports to manager.us
    _move(sign_in(TestClient(app)), application_id, "Screened", "Rejected")
    _run_notifications()
    assert not any(title in t for t in _texts(_user("manager.us@example.com")))
    assert not any("is now:" in t and title in t for t in _texts(_user("recruiter.us@example.com")))
