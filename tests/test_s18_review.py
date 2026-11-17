"""S-18 review endpoints (docs/design/architecture.md §4.4, R4): a recruiter approves or refuses a
document run held for review. AC-32 (tests/test_s18_workflow.py) calls the Conductor directly; these
tests go through HTTP."""
from __future__ import annotations

import io
import uuid
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from conftest import acknowledged
from jobsboard.adapters.clamav import FakeScanner
from jobsboard.adapters.context import fake_context
from jobsboard.api import app
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.orchestrator.runner import run_inline

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _resume(*lines: str) -> bytes:
    from docx import Document

    d = Document()
    for line in lines:
        d.add_paragraph(line)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


@pytest.fixture
def held(sign_in, tmp_path, monkeypatch):
    """A UK application whose resume mentions health, so Warden holds its run at compliance."""
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    ctx = fake_context(tmp_path, scanner=FakeScanner.clean())
    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": f"Review {uuid.uuid4().hex[:6]}", "description": "x", "level": "Mid", "location": "London",
        "office_id": "uk-lon", "required_skills": ["Java"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), "applicant.uk@example.com")
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]

    def upload(*lines: str) -> str:
        applicant.post(f"/applications/{application_id}/documents",
                       files={"file": ("cv.docx", _resume(*lines), DOCX)})
        run = recruiter.get(f"/applications/{application_id}/workflow").json()["runs"][-1]
        run_inline(run["run_id"], ctx=ctx)
        return run["run_id"]

    run_id = upload("Skills: Java, SQL", "Health: I have type 1 diabetes.")
    return {"recruiter": recruiter, "applicant": applicant, "application_id": application_id, "run_id": run_id,
            "ctx": ctx, "upload": upload, "sign_in": sign_in}


def test_approve_continues_the_run_to_a_score(held):
    resp = held["recruiter"].post(f"/workflow-runs/{held['run_id']}/approve")
    assert resp.status_code == 200
    body = resp.json()
    assert (body["run_id"], body["status"]) == (held["run_id"], "running")
    compliance = [s for s in body["steps"] if s["step"] == "compliance"][-1]
    assert compliance["status"] == "approved" and compliance["reviewed_by"]
    assert run_inline(held["run_id"], ctx=held["ctx"]) == "done"
    shown = held["recruiter"].get(f"/applications/{held['application_id']}").json()
    assert shown["fit_score"] == 100 and shown["matched_required"] == ["Java"]


def test_the_reviewer_recorded_is_the_recruiter(held):
    from jobsboard.auth.admin import get_user_by_email

    body = held["recruiter"].post(f"/workflow-runs/{held['run_id']}/approve").json()
    with transaction() as s:
        recruiter_id = get_user_by_email(s, "recruiter.us@example.com").id
    assert [s["reviewed_by"] for s in body["steps"] if s["step"] == "compliance"][-1] == recruiter_id


def test_refuse_ends_the_run_unscored(held):
    resp = held["recruiter"].post(f"/workflow-runs/{held['run_id']}/refuse")
    assert (resp.status_code, resp.json()["status"]) == (200, "rejected")
    assert run_inline(held["run_id"], ctx=held["ctx"]) == "rejected"
    assert held["recruiter"].get(f"/applications/{held['application_id']}").json()["fit_score"] is None


def test_access(held):
    url = f"/workflow-runs/{held['run_id']}/approve"
    assert TestClient(app).post(url).status_code == 401
    assert held["applicant"].post(url).status_code == 403
    manager = held["sign_in"](TestClient(app), "manager.us@example.com")
    assert manager.post(url).status_code == 403
    missing = held["recruiter"].post("/workflow-runs/no-such-run/refuse")
    assert (missing.status_code, missing.json()) == (
        404, {"detail": {"error": "run_not_found", "run_id": "no-such-run"}})


def test_a_run_that_is_not_paused_is_409(held):
    held["recruiter"].post(f"/workflow-runs/{held['run_id']}/approve")
    again = held["recruiter"].post(f"/workflow-runs/{held['run_id']}/refuse")  # now running
    assert (again.status_code, again.json()["detail"]) == (409, {
        "error": "run_not_paused", "run_id": held["run_id"], "status": "running"})
    run_inline(held["run_id"], ctx=held["ctx"])
    done = held["recruiter"].post(f"/workflow-runs/{held['run_id']}/approve")
    assert (done.status_code, done.json()["detail"]["status"]) == (409, "done")


def test_a_run_whose_application_is_being_erased_is_not_found(held):
    with transaction() as s:
        s.get(ApplicationRow, held["application_id"]).erasure_requested_at = datetime.now(UTC)
    assert held["recruiter"].post(f"/workflow-runs/{held['run_id']}/approve").status_code == 404
