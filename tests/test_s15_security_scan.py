"""Acceptance tests for S-15, security scan (docs/design/AG-2.md, S-8.md).

Written from AC-21 to AC-23 in backlog/backlog.md before any scan code existed. Not built yet, so
each test is skipped with a reason naming its AC. Do not delete or weaken these tests; remove a
skip only when the scan is built.

Test files are made here at test time (AG-2 §9), never committed. The scanner is the EICAR-aware
fake (AG-2 §9); the live ClamAV check is in tests/test_adapters.py.
"""
from __future__ import annotations

import hashlib
import io
import zipfile

import pytest

APPLICANT = "applicant.us@example.com"
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
# The standard, harmless anti-virus test string (www.eicar.org).
EICAR = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"


def _docx(text: str) -> bytes:
    from docx import Document

    doc = Document()
    doc.add_paragraph(text)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _with_macro(docx: bytes) -> bytes:
    """The same DOCX with a VBA macro part added (AG-2 R5b)."""
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(docx)) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            dst.writestr(item, src.read(item.filename))
        dst.writestr("word/vbaProject.bin", b"\xd0\xcf\x11\xe0 not a real macro project")
    return out.getvalue()


@pytest.fixture
def world(sign_in, new_application, tmp_path, monkeypatch):
    """An application, an applicant and a recruiter client, and a test context whose storage the
    portal shares (S-8 §4) and whose scanner flags the EICAR string."""
    from fastapi.testclient import TestClient

    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    _, application_id = new_application(APPLICANT)
    return {
        "application_id": application_id,
        "applicant": sign_in(TestClient(app), APPLICANT),
        "recruiter": sign_in(TestClient(app)),
        "ctx": fake_context(tmp_path, scanner=FakeScanner.eicar_aware()),
    }


def _upload_and_process(world, filename: str, content: bytes, content_type: str) -> tuple[dict, dict]:
    """Upload, run the document workflow inline, and return (the document, its run)."""
    from jobsboard.orchestrator.runner import run_inline

    app_id = world["application_id"]
    resp = world["applicant"].post(f"/applications/{app_id}/documents",
                                   files={"file": (filename, content, content_type)})
    assert resp.status_code == 202
    document_id = resp.json()["document_id"]

    page = world["recruiter"].get(f"/applications/{app_id}/workflow").json()
    document_runs = [r for r in page["runs"] if r["workflow"] == "document"]
    assert len(document_runs) == 1  # a fresh application with one upload (S-8 D5: one run per document)
    run_inline(document_runs[0]["run_id"], ctx=world["ctx"])
    page = world["recruiter"].get(f"/applications/{app_id}/workflow").json()
    run = next(r for r in page["runs"] if r["run_id"] == document_runs[0]["run_id"])
    docs = world["recruiter"].get(f"/applications/{app_id}/documents").json()["documents"]
    document = next(d for d in docs if d["document_id"] == document_id)
    return document, run


# AC-21: Given an applicant uploads the EICAR test file renamed `resume.pdf`, When the upload has
# been processed, Then the application shows "file refused: failed security scan", the recruiter
# cannot download the file, and no text was extracted from it.
@pytest.mark.skip(reason="AC-21: S-15 security scan not built yet")
def test_ac21_eicar_refused(world):
    document, run = _upload_and_process(world, "resume.pdf", EICAR, "application/pdf")

    assert document["status"] == "refused"
    assert document["refused_message"] == "file refused: failed security scan"
    assert world["recruiter"].get(f"/documents/{document['document_id']}/download").status_code == 404
    assert "extraction" not in [s["step"] for s in run["steps"]]


# AC-22: Given an applicant uploads a DOCX that contains a macro (`word/vbaProject.bin`), When the
# upload has been processed, Then the file is refused with the reason "active content", and the
# recruiter cannot download it.
@pytest.mark.skip(reason="AC-22: S-15 security scan not built yet")
def test_ac22_macro_docx_refused(world):
    document, _ = _upload_and_process(world, "resume.docx", _with_macro(_docx("Java and SQL.")), DOCX_TYPE)

    assert document["status"] == "refused"
    assert document["refused_reason"] == "active_content"
    assert "active content" in document["refused_message"]
    assert world["recruiter"].get(f"/documents/{document['document_id']}/download").status_code == 404


# AC-23: Given an applicant uploads a clean DOCX resume, When the upload has been processed, Then
# the scan step is recorded as clean with the scanner's version, and the recruiter can download
# the file with the same SHA-256 hash as the original.
@pytest.mark.skip(reason="AC-23: S-15 security scan not built yet")
def test_ac23_clean_docx_accepted_and_hash_kept(world):
    from jobsboard.adapters.clamav import FakeScanner

    original = _docx("Kubernetes and Java.")
    document, run = _upload_and_process(world, "resume.docx", original, DOCX_TYPE)

    scan_steps = [s for s in run["steps"] if s["step"] == "security_scan"]
    assert [s["status"] for s in scan_steps][-1] == "ok"
    assert document["status"] == "clean"
    assert document["scan_engine_version"] == FakeScanner.ENGINE

    download = world["recruiter"].get(f"/documents/{document['document_id']}/download")
    assert download.status_code == 200
    assert hashlib.sha256(download.content).hexdigest() == hashlib.sha256(original).hexdigest()
