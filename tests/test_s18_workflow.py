"""Acceptance tests for S-18, workflow visibility (docs/design/architecture.md §9).

Written from AC-31 to AC-33 in backlog/backlog.md before the agents they exercise exist.
Each test is skipped with a reason naming what it waits for. The When and Then parts use
interfaces already designed: the S-8 upload, the S-9 erasure request, the S-3 ranked list,
the Conductor's approve(), and the workflow page GET /applications/{id}/workflow.
The Given parts are written as `_given_*` helpers (AC-31 and AC-32 on 2026-11-16, AC-33 in
the S-9 design step). Do not delete or weaken these tests; remove a skip only when
everything it names is built.
"""
from __future__ import annotations

import pytest


def _given_mid_workflow(sign_in, new_application, tmp_path, monkeypatch) -> dict:
    """AC-33 Given: an application whose document workflow has finished extraction but not
    compliance (the next job is queued). The applicant (applicant.us) uploads (S-8 R5)."""
    import io

    from docx import Document
    from fastapi.testclient import TestClient

    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app
    from jobsboard.orchestrator.runner import run_inline

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    posting_id, application_id = new_application("applicant.us@example.com")
    resume = Document()
    resume.add_paragraph("Skills: Java, SQL")
    buf = io.BytesIO()
    resume.save(buf)
    sign_in(TestClient(app), "applicant.us@example.com").post(
        f"/applications/{application_id}/documents", files={"file": (
            "resume.docx", buf.getvalue(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document")})
    run = sign_in(TestClient(app)).get(f"/applications/{application_id}/workflow").json()["runs"][-1]
    # intake, security_scan, extraction: three jobs, then compliance is queued.
    assert run_inline(run["run_id"], ctx=fake_context(tmp_path, scanner=FakeScanner.clean()), max_jobs=3) == "running"
    return {"application_id": application_id, "posting_id": posting_id, "run_id": run["run_id"]}


def _pdf_upload() -> dict:
    return {"file": ("resume.pdf", b"%PDF-1.7\n% minimal test resume\n", "application/pdf")}


def _given_scanner_unreachable(sign_in, new_application, tmp_path, monkeypatch) -> dict:
    """AC-31 Given: a fake scanner that is unreachable; an application at Applied. The applicant
    uploads (S-8 R5); the fake adapters reach the run through `ctx` (adapters.context)."""
    from fastapi.testclient import TestClient

    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    posting_id, application_id = new_application("applicant.us@example.com")
    return {"application_id": application_id, "posting_id": posting_id,
            "applicant": sign_in(TestClient(app), "applicant.us@example.com"),
            "ctx": fake_context(tmp_path, scanner=FakeScanner.unreachable())}


def _given_held_for_review(sign_in, tmp_path, monkeypatch) -> dict:
    """AC-32 Given: a UK application whose resume mentions a health condition, so Warden returns
    needs_review; its document workflow has run to the pause."""
    import io

    from docx import Document
    from fastapi.testclient import TestClient

    from conftest import acknowledged
    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app
    from jobsboard.orchestrator.runner import run_inline

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": "Held for review", "description": "x", "level": "Mid", "location": "London",
        "office_id": "uk-lon", "required_skills": ["Java"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), "applicant.uk@example.com")
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    resume = Document()
    for line in ("Skills: Java, SQL", "Health: I have type 1 diabetes."):
        resume.add_paragraph(line)
    buf = io.BytesIO()
    resume.save(buf)
    applicant.post(f"/applications/{application_id}/documents", files={"file": (
        "resume.docx", buf.getvalue(),
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document")})
    run = recruiter.get(f"/applications/{application_id}/workflow").json()["runs"][-1]
    run_inline(run["run_id"], ctx=fake_context(tmp_path, scanner=FakeScanner.clean()))
    return {"application_id": application_id, "posting_id": posting_id, "run_id": run["run_id"]}


# AC-31: Given the virus scanner is unavailable, When an application's document workflow
# reaches the security scan step, Then after 3 attempts the recruiter's workflow page shows
# the run as failed at "security scan" with 3 attempts and the error.
def test_ac31_scan_unavailable_fails_after_three_attempts(sign_in, new_application, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from jobsboard.api import app
    from jobsboard.orchestrator.runner import run_inline

    ids = _given_scanner_unreachable(sign_in, new_application, tmp_path, monkeypatch)
    client = sign_in(TestClient(app))  # recruiter (Phase 0 step 5)

    resp = ids["applicant"].post(f"/applications/{ids['application_id']}/documents", files=_pdf_upload())
    assert resp.status_code == 202
    page = client.get(f"/applications/{ids['application_id']}/workflow").json()
    run_inline(page["runs"][-1]["run_id"], ctx=ids["ctx"])

    run = client.get(f"/applications/{ids['application_id']}/workflow").json()["runs"][-1]
    assert run["status"] == "failed"
    assert run["current_step"] == "security_scan"
    scan_attempts = [s for s in run["steps"] if s["step"] == "security_scan"]
    assert [s["attempt"] for s in scan_attempts] == [1, 2, 3]
    assert all(s["status"] == "retry" and s["error"] for s in scan_attempts)


# AC-32: Given an application is held for review at the compliance step, When the recruiter
# approves it, Then the run continues through scoring, and the application appears in the
# posting's ranked list.
def test_ac32_review_approved_continues_to_ranking(sign_in, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from jobsboard.api import app
    from jobsboard.orchestrator.runner import approve, run_inline

    ids = _given_held_for_review(sign_in, tmp_path, monkeypatch)
    client = sign_in(TestClient(app))  # recruiter (Phase 0 step 5)

    run = client.get(f"/applications/{ids['application_id']}/workflow").json()["runs"][-1]
    assert run["status"] == "paused"
    assert run["current_step"] == "compliance"

    approve(run["run_id"], reviewer="recruiter-1")
    run_inline(run["run_id"])

    run = client.get(f"/applications/{ids['application_id']}/workflow").json()["runs"][-1]
    assert run["status"] == "done"
    assert any(s["step"] == "scoring" and s["status"] == "ok" for s in run["steps"])
    ranked = client.get(f"/postings/{ids['posting_id']}/ranked").json()
    assert ids["application_id"] in [e["application_id"] for e in ranked]


# AC-33: Given an application's document workflow has not finished, When the applicant
# requests erasure, Then the run is cancelled and no later step writes any data for that
# application.
@pytest.mark.skip(reason="AC-33: needs AG-1 to AG-6, AG-9 Sweeper and the S-9 erasure endpoint")
def test_ac33_erasure_cancels_running_workflow(sign_in, new_application, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from jobsboard.api import app
    from jobsboard.orchestrator.runner import run_inline

    ids = _given_mid_workflow(sign_in, new_application, tmp_path, monkeypatch)
    client = sign_in(TestClient(app), "applicant.us@example.com")  # the applicant asks (S-9)

    resp = client.post(f"/applications/{ids['application_id']}/erasure")
    assert resp.status_code == 202
    run_inline(ids["run_id"])

    # The run's history goes with the application (AG-9), so the cancellation is checked
    # through what is left: no step of the document run wrote anything after the request.
    from sqlalchemy import select

    from jobsboard.db.engine import transaction
    from jobsboard.orchestrator.models import WorkflowRunRow, WorkflowStepRow

    with transaction() as s:
        run = s.get(WorkflowRunRow, ids["run_id"])
        assert run is None or run.status == "cancelled"
        later = s.execute(
            select(WorkflowStepRow).where(
                WorkflowStepRow.run_id == ids["run_id"],
                WorkflowStepRow.step.in_(["compliance", "skill_extraction", "scoring"]),
            )
        ).scalars().all()
        assert later == []
