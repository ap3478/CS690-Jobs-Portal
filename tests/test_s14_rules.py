"""S-14 rules (docs/design/S-14.md §4 to §7), added by the build task. The acceptance test is AC-20 in
tests/test_s14_ocr.py; Sentinel's and Scribe's image contract tests are in tests/agents/."""
from __future__ import annotations

import io
import shutil

import pytest
from fastapi.testclient import TestClient

from conftest import acknowledged
from jobsboard.adapters.clamav import FakeScanner
from jobsboard.adapters.context import fake_context
from jobsboard.api import app
from jobsboard.orchestrator.runner import run_inline

NEEDS_TESSERACT = pytest.mark.skipif(shutil.which("tesseract") is None, reason="OCR: tesseract is not installed")


def _image(fmt: str, lines: list[str] | None = None, size=(1700, 900)) -> bytes:
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", size, "white")
    if lines:
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", 30)
        except OSError:
            font = ImageFont.load_default(size=30)
        draw = ImageDraw.Draw(img)
        for i, line in enumerate(lines):
            draw.text((100, 80 + 50 * i), line, fill="black", font=font)
    buf = io.BytesIO()
    img.save(buf, fmt)
    return buf.getvalue()


RESUME = ["Jordan Applicant", "Experience", "Senior Engineer, Example Group (2021-2026)",
          "Built reporting services on PostgreSQL and Python for the finance team.",
          "Led data migrations and wrote documentation for every pipeline we owned.",
          "Skills", "PostgreSQL, Python, Airflow, SQL, Docker, Kubernetes"]


@pytest.fixture
def env(sign_in, tmp_path, monkeypatch):
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": "S-14 rule", "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["PostgreSQL"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), "applicant.ie@example.com")
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    ctx = fake_context(tmp_path, scanner=FakeScanner.clean())

    def upload(name: str, data: bytes, content_type: str = "application/octet-stream", max_jobs: int = 1000):
        resp = applicant.post(f"/applications/{application_id}/documents",
                              files={"file": (name, data, content_type)})
        assert resp.status_code == 202
        run = recruiter.get(f"/applications/{application_id}/workflow").json()["runs"][-1]
        status = run_inline(run["run_id"], ctx=ctx, max_jobs=max_jobs)
        (doc,) = [d for d in recruiter.get(f"/applications/{application_id}/documents").json()["documents"]
                  if d["document_id"] == resp.json()["document_id"]]
        return doc, status

    return {"recruiter": recruiter, "application_id": application_id, "upload": upload}


def test_images_are_detected_by_content_whatever_their_name(env):
    from jobsboard.agents.intake import detect_type

    assert detect_type(_image("JPEG")[:16], io.BytesIO(_image("JPEG"))) == "jpeg"
    assert detect_type(_image("PNG")[:16], io.BytesIO(_image("PNG"))) == "png"
    doc, _ = env["upload"]("resume.pdf", _image("PNG"), "application/pdf", max_jobs=2)  # misnamed
    assert doc["status"] == "clean"


def test_a_clean_image_downloads_with_its_image_type(env):
    data = _image("JPEG")
    doc, _ = env["upload"]("scan.jpg", data, max_jobs=2)  # Porter and Sentinel only
    resp = env["recruiter"].get(f"/documents/{doc['document_id']}/download")
    assert (resp.status_code, resp.headers["content-type"], resp.content) == (200, "image/jpeg", data)


def test_an_oversized_image_is_refused_with_its_message(env):
    from PIL import Image

    buf = io.BytesIO()
    Image.new("1", (8000, 5001)).save(buf, "PNG")
    doc, _ = env["upload"]("huge.png", buf.getvalue())
    assert (doc["status"], doc["refused_reason"], doc["refused_message"]) == (
        "refused", "image_too_large", "file refused: the image is too large")


@NEEDS_TESSERACT
def test_a_jpeg_photo_is_read_and_scored(env):
    doc, status = env["upload"]("photo.jpg", _image("JPEG", RESUME))
    assert status == "done"
    assert "PostgreSQL" in env["recruiter"].get(f"/applications/{env['application_id']}").json()["matched_required"]


@NEEDS_TESSERACT
def test_a_blank_image_goes_to_review(env):
    _, status = env["upload"]("blank.png", _image("PNG"))
    assert status == "paused"
    run = env["recruiter"].get(f"/applications/{env['application_id']}/workflow").json()["runs"][-1]
    assert (run["current_step"], run["reason"]) == ("extraction", "extraction: no_text")


@NEEDS_TESSERACT
def test_a_scanned_pdf_without_a_text_layer_is_ocrd(env):
    from PIL import Image

    img = Image.open(io.BytesIO(_image("PNG", RESUME)))
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "PDF", resolution=200)  # an image-only PDF, no text layer
    doc, status = env["upload"]("scan.pdf", buf.getvalue())
    assert status == "done"
    from sqlalchemy import text

    from jobsboard.db.engine import transaction

    with transaction() as s:
        method = s.execute(text("SELECT extraction_method FROM documents WHERE id = :d"),
                           {"d": doc["document_id"]}).scalar_one()
    assert method == "pdf_ocr"
