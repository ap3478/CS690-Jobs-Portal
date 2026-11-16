"""Acceptance test for S-8, resume upload (docs/design/S-8.md).

Written from AC-14 in backlog/backlog.md before any S-8 code existed. S-8 is not built yet, so
the test is skipped with a reason naming its AC. Do not delete or weaken it; remove the skip only
when S-8 is built.

Designed interfaces used: the upload, document list and download endpoints (S-8 §4); the
workflow page, which lists document runs (S-8 D5); `run_inline` with a test `AgentContext`
(`jobsboard.adapters.context.fake_context`); and the EICAR-aware fake scanner (AG-2 §9).
"""
from __future__ import annotations

import hashlib
import io

import pytest

APPLICANT = "applicant.us@example.com"


def _docx(text: str) -> bytes:
    from docx import Document

    doc = Document()
    doc.add_paragraph(text)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _run_document_workflows(recruiter, application_id: str, ctx) -> None:
    from jobsboard.orchestrator.runner import run_inline

    for run in recruiter.get(f"/applications/{application_id}/workflow").json()["runs"]:
        if run["status"] == "running":
            run_inline(run["run_id"], ctx=ctx)


# AC-14: Given an applicant has a DOCX resume, When they upload it with their application, Then
# the recruiter's view of the application lists the file by name, and its download has the same
# SHA-256 hash as the original.
@pytest.mark.skip(reason="AC-14: S-8 not built yet")
def test_ac14_docx_upload_hash_matches(sign_in, new_application, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))  # the portal and the agents share it
    ctx = fake_context(tmp_path, scanner=FakeScanner.eicar_aware())
    _, application_id = new_application(APPLICANT)
    original = _docx("Seven years of Java services.")

    applicant = sign_in(TestClient(app), APPLICANT)
    upload = applicant.post(
        f"/applications/{application_id}/documents",
        files={"file": ("resume.docx", original,
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert upload.status_code == 202

    recruiter = sign_in(TestClient(app))
    _run_document_workflows(recruiter, application_id, ctx)

    docs = recruiter.get(f"/applications/{application_id}/documents").json()["documents"]
    listed = [d for d in docs if d["document_id"] == upload.json()["document_id"]]
    assert [d["filename"] for d in listed] == ["resume.docx"]

    download = recruiter.get(f"/documents/{listed[0]['document_id']}/download")
    assert download.status_code == 200
    assert hashlib.sha256(download.content).hexdigest() == hashlib.sha256(original).hexdigest()
