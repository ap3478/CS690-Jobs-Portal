"""Acceptance tests for S-9, right to erasure (docs/design/S-9.md, AG-9.md).

Written from AC-15 and AC-34 in backlog/backlog.md before any erasure code existed. Each test runs
for a UK, an EU and an OTHER application. Not built yet, so the module is skipped with a reason
naming both ACs. Do not delete or weaken these tests; remove the skip only when S-9 and Sweeper are
built, with Aditya's approval.
"""
from __future__ import annotations

import io

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.skip(reason="AC-15, AC-34: S-9 and AG-9 Sweeper not built yet")

DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

# (applicant, posting office, expected jurisdiction)
CASES = [
    ("applicant.uk@example.com", "uk-lon", "UK"),
    ("applicant.ie@example.com", "ie-dub", "EU"),
    ("applicant.us@example.com", "us-nyc", "OTHER"),
]


def _processed_application(sign_in, tmp_path, monkeypatch, email: str, office_id: str) -> dict:
    """An application whose resume has finished the document workflow."""
    from docx import Document

    from conftest import acknowledged
    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app
    from jobsboard.orchestrator.runner import run_inline

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": "Erasure check", "description": "x", "level": "Mid", "location": "anywhere",
        "office_id": office_id, "required_skills": ["Java"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), email)
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    resume = Document()
    resume.add_paragraph("Skills: Java, SQL")
    buf = io.BytesIO()
    resume.save(buf)
    document_id = applicant.post(f"/applications/{application_id}/documents", files={
        "file": ("resume.docx", buf.getvalue(), DOCX_TYPE)}).json()["document_id"]
    ctx = fake_context(tmp_path, scanner=FakeScanner.clean())
    (run,) = [r for r in recruiter.get(f"/applications/{application_id}/workflow").json()["runs"]
              if r["workflow"] == "document"]
    assert run_inline(run["run_id"], ctx=ctx) == "done"
    return {"recruiter": recruiter, "applicant": applicant, "posting_id": posting_id,
            "application_id": application_id, "document_id": document_id, "doc_run_id": run["run_id"],
            "ctx": ctx, "storage_dir": tmp_path}


def _erasure_run_id(request_id: str) -> str:
    from sqlalchemy import select

    from jobsboard.db.engine import transaction
    from jobsboard.orchestrator.models import WorkflowRunRow

    with transaction() as s:
        return s.execute(select(WorkflowRunRow.id).where(WorkflowRunRow.subject_id == request_id)).scalar_one()


# AC-15: Given an applicant has an application with an uploaded resume, When they request erasure,
# Then within ERASURE_MAX_MINUTES the recruiter's pipeline no longer lists them and the resume
# download returns "not found".
@pytest.mark.parametrize(("email", "office_id", "jurisdiction"), CASES)
def test_ac15_erasure_within_limit(sign_in, tmp_path, monkeypatch, email, office_id, jurisdiction):
    from datetime import UTC, datetime, timedelta

    from jobsboard import settings

    given = _processed_application(sign_in, tmp_path, monkeypatch, email, office_id)
    asked = datetime.now(UTC)
    resp = given["applicant"].post(f"/applications/{given['application_id']}/erasure")
    assert resp.status_code == 202

    stages = given["recruiter"].get(f"/postings/{given['posting_id']}/pipeline").json()["stages"]
    assert all(given["application_id"] not in ids for ids in stages.values())
    assert given["recruiter"].get(f"/documents/{given['document_id']}/download").status_code == 404
    assert datetime.now(UTC) - asked < timedelta(minutes=settings.ERASURE_MAX_MINUTES)


# AC-34: Given an applicant's application has finished its document workflow, When they request
# erasure and it completes, Then no database table holds a row for that application (including
# workflow steps and skills), no stored object remains under quarantine/ or clean/, and the audit
# log holds one erasure record with no personal data.
@pytest.mark.parametrize(("email", "office_id", "jurisdiction"), CASES)
def test_ac34_nothing_left_after_erasure(sign_in, tmp_path, monkeypatch, email, office_id, jurisdiction):
    from sqlalchemy import text

    from jobsboard.db.engine import transaction
    from jobsboard.orchestrator.runner import run_inline

    given = _processed_application(sign_in, tmp_path, monkeypatch, email, office_id)
    app_id, doc_id = given["application_id"], given["document_id"]
    request_id = given["applicant"].post(f"/applications/{app_id}/erasure").json()["request_id"]
    assert run_inline(_erasure_run_id(request_id), ctx=given["ctx"]) == "done"
    shown = given["applicant"].get(f"/erasure-requests/{request_id}").json()
    assert shown["status"] == "done" and shown["completed_at"]

    with transaction() as s:
        for table, column, value in [
            ("applications", "application_id", app_id), ("documents", "application_id", app_id),
            ("compliance_findings", "document_id", doc_id), ("application_skills", "application_id", app_id),
            ("skill_extractions", "application_id", app_id), ("scores", "application_id", app_id),
            ("workflow_runs", "subject_id", doc_id), ("workflow_steps", "run_id", given["doc_run_id"]),
            ("jobs", "run_id", given["doc_run_id"]), ("erasure_requests", "application_id", app_id),
        ]:
            count = s.execute(text(f"SELECT count(*) FROM {table} WHERE {column} = :v"), {"v": value}).scalar_one()
            assert count == 0, table
        audit = s.execute(text("SELECT * FROM erasure_audit WHERE request_id = :r"), {"r": request_id}).mappings().all()

    for area in ("uploads", "quarantine", "clean"):
        folder = given["storage_dir"] / area / app_id
        assert not folder.exists() or not any(folder.iterdir()), area

    assert len(audit) == 1
    record = " ".join(str(v) for v in audit[0].values())
    for personal in (email, app_id, doc_id, "resume.docx", "Applicant", "Java"):
        assert personal not in record
    assert (audit[0]["jurisdiction"], audit[0]["origin"]) == (jurisdiction, "applicant")
