"""S-9 rules (docs/design/S-9.md §4 to §8), added by the build task. Acceptance tests: AC-15 and
AC-34 in tests/test_s9_erasure.py, AC-33 in tests/test_s18_workflow.py; Sweeper's contract tests in
tests/agents/test_ag9_erasure.py."""
from __future__ import annotations

import io
import threading
from datetime import UTC, date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text

from conftest import acknowledged
from jobsboard.api import app
from jobsboard.db.engine import transaction
from jobsboard.db.erasure import ErasureRequestRow
from jobsboard.db.models import ApplicationRow
from jobsboard.orchestrator.models import WorkflowRunRow

ALEX = "applicant.us@example.com"
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _resume() -> bytes:
    from docx import Document

    d = Document()
    d.add_paragraph("Skills: Java")
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


@pytest.fixture
def env(sign_in, tmp_path, monkeypatch):
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": "S-9 rules", "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["Java"]}).json()["posting_id"]
    alex = sign_in(TestClient(app), ALEX)
    application_id = alex.post(f"/postings/{posting_id}/applications",
                               json=acknowledged(alex, posting_id)).json()["application_id"]
    document_id = alex.post(f"/applications/{application_id}/documents",
                            files={"file": ("cv.docx", _resume(), DOCX_TYPE)}).json()["document_id"]
    return {"recruiter": recruiter, "alex": alex, "posting_id": posting_id, "application_id": application_id,
            "document_id": document_id, "sign_in": sign_in}


def _erase(env):
    return env["alex"].post(f"/applications/{env['application_id']}/erasure")


# --- D3 check order, R5 who, D5 any stage -------------------------------------------------------


def test_check_order_and_who_may_ask(env):
    url = f"/applications/{env['application_id']}/erasure"
    assert TestClient(app).post(url).status_code == 401
    assert env["recruiter"].post(url).status_code == 403
    other = env["sign_in"](TestClient(app), "applicant.uk@example.com")
    resp = other.post(url)
    assert (resp.status_code, resp.json()["detail"]["error"]) == (404, "application_not_found")
    assert env["alex"].post("/applications/no-such-application/erasure").status_code == 404


@pytest.mark.parametrize("stage", ["Screened", "Interview", "Offer", "Rejected"])
def test_erasure_is_allowed_at_any_stage(env, stage):
    path = {"Screened": ["Screened"], "Interview": ["Screened", "Interview"],
            "Offer": ["Screened", "Interview", "Offer"], "Rejected": ["Rejected"]}[stage]
    for to_stage in path:
        assert env["recruiter"].post(f"/applications/{env['application_id']}/stage",
                                     json={"to_stage": to_stage}).status_code == 200
    assert _erase(env).status_code == 202


def test_the_response_and_the_request_record(env):
    resp = _erase(env)
    body = resp.json()
    assert resp.status_code == 202
    assert set(body) == {"request_id", "status", "requested_at", "deadline_at", "completed_at"}
    assert (body["status"], body["completed_at"]) == ("pending", None)
    requested, deadline = (datetime.fromisoformat(body[k]) for k in ("requested_at", "deadline_at"))
    assert deadline - requested == timedelta(minutes=5)
    with transaction() as s:
        row = s.get(ErasureRequestRow, body["request_id"])
        assert (row.origin, row.jurisdiction, row.legal_entity) == ("applicant", "OTHER", "Example Group Inc.")
        assert len(row.subject_hash) == 64 and row.subject_hash != row.requester_hash
        runs = s.execute(select(WorkflowRunRow).where(WorkflowRunRow.subject_id == body["request_id"])).scalars().all()
        assert [r.workflow for r in runs] == ["erasure"]


# --- R6 one at a time ---------------------------------------------------------------------------


def test_a_repeat_returns_the_pending_request(env):
    first = _erase(env).json()
    again = _erase(env)
    assert again.status_code == 202 and again.json()["request_id"] == first["request_id"]


def test_two_requests_at_once_make_one(env):
    results: list[str] = []

    def ask() -> None:
        results.append(_erase(env).json()["request_id"])

    threads = [threading.Thread(target=ask) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=10)
    assert len(results) == 2 and results[0] == results[1]
    with transaction() as s:
        assert s.execute(text("SELECT count(*) FROM erasure_requests WHERE application_id = :a"),
                         {"a": env["application_id"]}).scalar_one() == 1


# --- GET /erasure-requests/{id} -----------------------------------------------------------------


def test_only_the_requester_reads_the_request(env):
    request_id = _erase(env).json()["request_id"]
    assert env["alex"].get(f"/erasure-requests/{request_id}").json()["status"] == "pending"
    assert env["recruiter"].get(f"/erasure-requests/{request_id}").status_code == 403
    other = env["sign_in"](TestClient(app), "applicant.uk@example.com")
    resp = other.get(f"/erasure-requests/{request_id}")
    assert (resp.status_code, resp.json()["detail"]["error"]) == (404, "erasure_request_not_found")
    assert env["alex"].get("/erasure-requests/no-such-request").status_code == 404


# --- D6 hide and freeze -------------------------------------------------------------------------


def test_the_application_is_hidden_and_frozen_from_the_request(env):
    app_id, posting_id = env["application_id"], env["posting_id"]
    _erase(env)
    r, a = env["recruiter"], env["alex"]
    assert all(app_id not in ids for ids in r.get(f"/postings/{posting_id}/pipeline").json()["stages"].values())
    assert app_id not in [e["application_id"] for e in r.get(f"/postings/{posting_id}/ranked").json()]
    for url in (f"/applications/{app_id}", f"/applications/{app_id}/workflow", f"/applications/{app_id}/documents"):
        assert r.get(url).status_code == 404, url
    assert a.get(f"/applications/{app_id}/documents").status_code == 404
    assert app_id not in [x["application_id"] for x in a.get("/me/applications").json()["applications"]]
    assert r.get(f"/documents/{env['document_id']}/download").status_code == 404
    upload = a.post(f"/applications/{app_id}/documents", files={"file": ("cv.docx", _resume(), DOCX_TYPE)})
    assert (upload.status_code, upload.json()["detail"]) == (
        409, {"error": "erasure_pending", "application_id": app_id})
    stage = r.post(f"/applications/{app_id}/stage", json={"to_stage": "Screened"})
    assert (stage.status_code, stage.json()["detail"]["error"]) == (409, "erasure_pending")
    assert a.post(f"/postings/{posting_id}/applications",
                  json=acknowledged(a, posting_id)).json()["detail"]["error"] == "already_applied"


def test_the_documents_runs_are_cancelled_by_the_request(env):
    with transaction() as s:
        run_id = s.execute(select(WorkflowRunRow.id).where(
            WorkflowRunRow.subject_id == env["document_id"])).scalar_one()
    _erase(env)
    with transaction() as s:
        assert s.get(WorkflowRunRow, run_id).status == "cancelled"


def test_a_missing_hash_key_stores_nothing(env, monkeypatch):
    monkeypatch.setenv("ERASURE_HASH_KEY", "")
    monkeypatch.setattr("jobsboard.settings.get_value", lambda name: None if name == "ERASURE_HASH_KEY" else
                        __import__("os").environ.get(name))
    with pytest.raises(Exception, match="ERASURE_HASH_KEY"):
        _erase(env)
    with transaction() as s:
        assert s.get(ApplicationRow, env["application_id"]).erasure_requested_at is None
        assert s.execute(text("SELECT count(*) FROM erasure_requests WHERE application_id = :a"),
                         {"a": env["application_id"]}).scalar_one() == 0


# --- D7 retention, D8 deadline ------------------------------------------------------------------


def test_retention_starts_erasure_for_expired_applications_only(env, new_application):
    from jobsboard.erasure import check_retention

    _, keep_id = new_application(ALEX)
    with transaction() as s:
        s.get(ApplicationRow, env["application_id"]).retention_until = date(2026, 1, 1)
        s.get(ApplicationRow, keep_id).retention_until = date(2099, 1, 1)
    started = check_retention(now=lambda: datetime(2026, 11, 16, tzinfo=UTC))
    assert started >= 1
    with transaction() as s:
        assert s.get(ApplicationRow, env["application_id"]).erasure_requested_at is not None
        assert s.get(ApplicationRow, keep_id).erasure_requested_at is None
        row = s.execute(select(ErasureRequestRow).where(
            ErasureRequestRow.application_id == env["application_id"])).scalar_one()
        assert (row.origin, row.requester_hash) == ("retention", None)
    assert check_retention(now=lambda: datetime(2026, 11, 16, tzinfo=UTC)) == 0  # not twice


def test_a_late_request_alerts_once_and_is_retried_every_ten_minutes(env, monkeypatch):
    """Checks this request only: other tests leave their own pending requests behind."""
    from jobsboard.adapters.mail import FakeMailer
    from jobsboard.erasure import check_deadlines

    monkeypatch.setenv("ALERT_EMAIL_TO", "admin@example.com")
    request_id = _erase(env).json()["request_id"]
    with transaction() as s:  # the erasure run failed (storage down, 3 attempts)
        run = s.execute(select(WorkflowRunRow).where(WorkflowRunRow.subject_id == request_id)).scalar_one()
        run.status = "failed"
        base = s.get(ErasureRequestRow, request_id).requested_at
    mailer = FakeMailer()

    def state() -> tuple[bool, int, int]:
        with transaction() as s:
            alerted = s.get(ErasureRequestRow, request_id).alerted_at is not None
            runs = s.execute(select(WorkflowRunRow).where(WorkflowRunRow.subject_id == request_id)).scalars().all()
        mails = sum(request_id in body for _, _, body in mailer.sent)
        return alerted, mails, len(runs)

    check_deadlines(now=lambda: base + timedelta(minutes=4), mailer=mailer)
    assert state() == (False, 0, 1)  # not late yet
    check_deadlines(now=lambda: base + timedelta(minutes=6), mailer=mailer)
    assert state() == (True, 1, 1)  # late: one alert; the failed run is only 6 minutes old
    check_deadlines(now=lambda: base + timedelta(minutes=11), mailer=mailer)
    assert state() == (True, 1, 2)  # no second alert; a new run once the failed one is 10+ minutes old
    check_deadlines(now=lambda: base + timedelta(minutes=12), mailer=mailer)
    assert state() == (True, 1, 2)  # the new run is still running
