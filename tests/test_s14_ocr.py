"""Acceptance test for S-14, text from scanned resumes (docs/design/S-14.md, AG-3 R8 to R10).

Written from AC-20 in backlog/backlog.md before any OCR code existed. Not built yet, so the test is
skipped with a reason naming its AC. Do not delete or weaken it; remove the first skip only when
S-14 is built, with Aditya's approval. The second skip stays: OCR needs the `tesseract` binary, which
the Docker image and the CI test job install (S-14 D5); a local machine without it skips, as the
live ClamAV test does.
"""
from __future__ import annotations

import io
import shutil

import pytest
from fastapi.testclient import TestClient

NEEDS_TESSERACT = pytest.mark.skipif(shutil.which("tesseract") is None, reason="OCR: tesseract is not installed")


def _png_scan(lines: list[str]) -> bytes:
    """A clean, synthetic resume scan (S-14 §10's clean case), made at test time."""
    from PIL import Image, ImageDraw, ImageFont

    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 30)
    except OSError:
        font = ImageFont.load_default(size=30)
    img = Image.new("L", (1700, 1000), 255)
    draw = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        draw.text((120, 120 + 52 * i), line, fill=0, font=font)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


# AC-20: Given an applicant uploads a PNG scan of a resume whose text includes "PostgreSQL", When the
# recruiter opens the application, Then the application's extracted text includes "PostgreSQL".
@pytest.mark.skip(reason="AC-20: S-14 not built yet")
@NEEDS_TESSERACT
def test_ac20_png_scan_text_extracted(sign_in, tmp_path, monkeypatch):
    from sqlalchemy import text

    from conftest import acknowledged
    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app
    from jobsboard.db.engine import transaction
    from jobsboard.orchestrator.runner import run_inline

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": "OCR check", "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["PostgreSQL"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), "applicant.ie@example.com")
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    scan = _png_scan(["Jordan Applicant", "Experience", "Senior Engineer, Example Group (2021-2026)",
                      "Built reporting services on PostgreSQL and Python.", "Led data migrations for finance.",
                      "Skills", "PostgreSQL, Python, Airflow, SQL, Docker, Kubernetes"])
    resp = applicant.post(f"/applications/{application_id}/documents", files={"file": ("scan.png", scan, "image/png")})
    assert resp.status_code == 202
    document_id = resp.json()["document_id"]
    run = recruiter.get(f"/applications/{application_id}/workflow").json()["runs"][-1]
    assert run_inline(run["run_id"], ctx=fake_context(tmp_path, scanner=FakeScanner.clean())) == "done"

    with transaction() as s:
        extracted, method = s.execute(text("SELECT extracted_text, extraction_method FROM documents WHERE id = :d"),
                                      {"d": document_id}).one()
    assert "PostgreSQL" in extracted and method == "ocr"
    shown = recruiter.get(f"/applications/{application_id}").json()  # the recruiter opens the application
    assert "PostgreSQL" in shown["matched_required"]
