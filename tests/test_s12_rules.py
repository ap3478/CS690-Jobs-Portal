"""S-12 rules (docs/design/S-12.md §4 to §7), added by the build task. The acceptance test is AC-18
in tests/test_s12_explanation.py; Narrator's contract tests are in tests/agents/test_ag7_explanation.py."""
from __future__ import annotations

import io
import uuid

import pytest
from fastapi.testclient import TestClient

from conftest import acknowledged
from jobsboard.adapters.clamav import FakeScanner
from jobsboard.adapters.context import fake_context
from jobsboard.api import app
from jobsboard.orchestrator.runner import run_inline

DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
MANAGER = "manager.us@example.com"


def _resume(line: str) -> bytes:
    from docx import Document

    d = Document()
    d.add_paragraph(line)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


@pytest.fixture
def env(sign_in, tmp_path, monkeypatch):
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": f"S-12 rule {uuid.uuid4().hex[:6]}", "description": "x", "level": "Mid", "location": "NY",
        "office_id": "us-nyc", "required_skills": ["Java", "kdb+"], "preferred_skills": ["SQL"],
        "hiring_manager_email": MANAGER}).json()["posting_id"]
    applicant = sign_in(TestClient(app), "applicant.ie@example.com")  # does not report to MANAGER
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    ctx = fake_context(tmp_path, scanner=FakeScanner.clean())

    def upload(line: str) -> str:
        applicant.post(f"/applications/{application_id}/documents",
                       files={"file": ("cv.docx", _resume(line), DOCX_TYPE)})
        run = recruiter.get(f"/applications/{application_id}/workflow").json()["runs"][-1]
        assert run_inline(run["run_id"], ctx=ctx) == "done"
        return run["run_id"]

    return {"recruiter": recruiter, "posting_id": posting_id, "application_id": application_id,
            "upload": upload, "sign_in": sign_in}


def test_a_resume_runs_through_seven_steps_to_an_explanation(env):
    env["upload"]("Skills: Java, SQL")
    run = env["recruiter"].get(f"/applications/{env['application_id']}/workflow").json()["runs"][-1]
    assert [s["step"] for s in run["steps"]][-2:] == ["scoring", "explanation"]
    shown = env["recruiter"].get(f"/applications/{env['application_id']}").json()
    assert shown["explanation"] == (
        "Matches 1 of 2 required skills: Java; missing kdb+. Matches 1 of 1 preferred skills: SQL.")
    assert "explanation_source" not in shown


def test_before_scoring_the_explanation_is_null(env):
    shown = env["recruiter"].get(f"/applications/{env['application_id']}").json()
    assert (shown["fit_score"], shown["explanation"]) == (None, None)


def test_a_new_resume_replaces_the_explanation(env):
    env["upload"]("Skills: Java")
    env["upload"]("Skills: Java, kdb+, SQL")
    shown = env["recruiter"].get(f"/applications/{env['application_id']}").json()
    assert shown["explanation"] == (
        "Matches 2 of 2 required skills: Java, kdb+. Matches 1 of 1 preferred skills: SQL.")


def test_the_comparison_shows_it_to_the_assigned_manager(env):
    env["upload"]("Skills: Java")
    for stage in ("Screened", "Interview"):
        env["recruiter"].post(f"/applications/{env['application_id']}/stage", json={"to_stage": stage})
    manager = env["sign_in"](TestClient(app), MANAGER)
    (candidate,) = manager.get(f"/postings/{env['posting_id']}/comparison").json()["candidates"]
    assert candidate["explanation"] == (
        "Matches 1 of 2 required skills: Java; missing kdb+. Matches 0 of 1 preferred skills; missing SQL.")
    assert "explanation_source" not in candidate
    assert manager.get(f"/applications/{env['application_id']}").status_code == 403  # access unchanged


def test_an_unscored_candidate_in_the_comparison_has_null(env):
    for stage in ("Screened", "Interview"):
        env["recruiter"].post(f"/applications/{env['application_id']}/stage", json={"to_stage": stage})
    (candidate,) = env["recruiter"].get(f"/postings/{env['posting_id']}/comparison").json()["candidates"]
    assert (candidate["fit_score"], candidate["explanation"]) == (None, None)
