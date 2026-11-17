"""S-10 rules (docs/design/S-10.md §4 to §7), added by the build task. The acceptance test is AC-16 in
tests/test_s10_withdrawn.py."""
from __future__ import annotations

import io
import uuid
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from conftest import acknowledged
from jobsboard.api import app
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.orchestrator.models import WorkflowRunRow
from jobsboard.orchestrator.runner import run_inline

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@pytest.fixture
def env(sign_in):
    recruiter = sign_in(TestClient(app))
    title = f"S-10 rule {uuid.uuid4().hex[:6]}"
    posting_id = recruiter.post("/postings", json={
        "title": title, "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["Java"]}).json()["posting_id"]

    def apply(email: str = "applicant.uk@example.com"):
        applicant = sign_in(TestClient(app), email)
        application_id = applicant.post(f"/postings/{posting_id}/applications",
                                        json=acknowledged(applicant, posting_id)).json()["application_id"]
        return applicant, application_id

    def move(application_id: str, *stages: str):
        resp = None
        for stage in stages:
            resp = recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": stage})
        return resp

    return {"recruiter": recruiter, "posting_id": posting_id, "title": title, "apply": apply, "move": move,
            "sign_in": sign_in}


def _withdraw(client, application_id: str):
    return client.post(f"/applications/{application_id}/withdraw")


# --- R2 who -------------------------------------------------------------------------------------


def test_the_applicant_withdraws_their_own_and_the_response_is_s1s(env):
    applicant, application_id = env["apply"]()
    resp = _withdraw(applicant, application_id)
    assert resp.status_code == 200
    assert set(resp.json()) == {"application_id", "posting_id", "applicant_id", "stage"}
    assert resp.json()["stage"] == "Withdrawn"


def test_access_rules(env):
    applicant, application_id = env["apply"]()
    assert TestClient(app).post(f"/applications/{application_id}/withdraw").status_code == 401
    assert _withdraw(env["recruiter"], application_id).json() == {"detail": {"error": "forbidden"}}
    other = env["sign_in"](TestClient(app), "applicant.ie@example.com")
    not_theirs = _withdraw(other, application_id)
    missing = _withdraw(applicant, uuid.uuid4().hex)
    assert not_theirs.status_code == missing.status_code == 404
    assert not_theirs.json()["detail"]["error"] == missing.json()["detail"]["error"] == "application_not_found"
    assert applicant.post(f"/applications/{application_id}/stage",
                          json={"to_stage": "Withdrawn"}).status_code == 403  # recruiters only
    assert env["move"](application_id, "Withdrawn").json()["stage"] == "Withdrawn"  # a recruiter may


def test_a_body_is_ignored(env):
    applicant, application_id = env["apply"]()
    resp = applicant.post(f"/applications/{application_id}/withdraw", content=b"not json at all")
    assert (resp.status_code, resp.json()["stage"]) == (200, "Withdrawn")


def test_an_application_being_erased_is_not_found(env):
    applicant, application_id = env["apply"]()
    with transaction() as s:
        s.get(ApplicationRow, application_id).erasure_requested_at = datetime.now(UTC)
    assert _withdraw(applicant, application_id).status_code == 404


# --- R3 from where, R4 final --------------------------------------------------------------------


@pytest.mark.parametrize("path", [(), ("Screened",), ("Screened", "Interview"), ("Screened", "Interview", "Offer")])
def test_withdrawal_from_every_open_stage(env, path):
    applicant, application_id = env["apply"]()
    env["move"](application_id, *path)
    assert _withdraw(applicant, application_id).json()["stage"] == "Withdrawn"


@pytest.mark.parametrize("final", ["Rejected", "Withdrawn"])
def test_never_from_a_final_stage(env, final):
    applicant, application_id = env["apply"]()
    env["move"](application_id, final)
    resp = _withdraw(applicant, application_id)
    assert (resp.status_code, resp.json()) == (409, {"detail": {
        "error": "invalid_transition", "from_stage": final, "to_stage": "Withdrawn"}})


def test_withdrawn_is_final_and_cannot_be_reapplied(env):
    applicant, application_id = env["apply"]()
    _withdraw(applicant, application_id)
    for stage in ("Applied", "Screened", "Rejected"):
        assert env["move"](application_id, stage).status_code == 409
    again = applicant.post(f"/postings/{env['posting_id']}/applications",
                           json=acknowledged(applicant, env["posting_id"]))
    assert (again.status_code, again.json()["detail"]["error"]) == (409, "already_applied")


# --- R5 left out, display -----------------------------------------------------------------------


def test_left_out_of_the_ranked_list_but_listed_in_the_pipeline(env):
    applicant, application_id = env["apply"]()
    _, kept = env["apply"]("applicant.ie@example.com")
    _withdraw(applicant, application_id)
    ranked = [e["application_id"] for e in env["recruiter"].get(f"/postings/{env['posting_id']}/ranked").json()]
    assert ranked == [kept]
    stages = env["recruiter"].get(f"/postings/{env['posting_id']}/pipeline").json()["stages"]
    assert list(stages)[-1] == "Withdrawn" and stages["Withdrawn"] == [application_id]


def test_the_pipeline_always_has_a_withdrawn_list(env):
    assert env["recruiter"].get(f"/postings/{env['posting_id']}/pipeline").json()["stages"]["Withdrawn"] == []


def test_the_applicant_sees_withdrawn_without_rejection_fields(env):
    applicant, application_id = env["apply"]()
    _withdraw(applicant, application_id)
    (entry,) = [a for a in applicant.get("/me/applications").json()["applications"]
                if a["application_id"] == application_id]
    assert (entry["status"], entry["last_stage_reached"], entry["feedback_contact"]) == ("Withdrawn", None, None)


# --- R6 notice ----------------------------------------------------------------------------------


def test_the_applicant_is_told_and_their_manager_is_not(env):
    applicant, application_id = env["apply"]("applicant.us@example.com")  # reports to manager.us
    _withdraw(applicant, application_id)
    with transaction() as s:
        run_ids = s.execute(select(WorkflowRunRow.id).where(
            WorkflowRunRow.workflow == "notification", WorkflowRunRow.status == "running")).scalars().all()
    for run_id in run_ids:
        run_inline(run_id)
    mine = [n["text"] for n in applicant.get("/me/notifications").json()["notifications"]]
    assert f"Your application for {env['title']} is now: Withdrawn." in mine
    manager = env["sign_in"](TestClient(app), "manager.us@example.com")
    assert not any(env["title"] in n["text"] for n in manager.get("/me/notifications").json()["notifications"])


# --- R7 erasure, R8 closed ----------------------------------------------------------------------


def test_a_withdrawn_application_can_still_be_erased(env):
    applicant, application_id = env["apply"]()
    _withdraw(applicant, application_id)
    assert applicant.post(f"/applications/{application_id}/erasure").status_code == 202


def test_uploads_to_a_withdrawn_application_are_refused(env, tmp_path, monkeypatch):
    from docx import Document

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    applicant, application_id = env["apply"]()
    _withdraw(applicant, application_id)
    d = Document()
    d.add_paragraph("Skills: Java")
    buf = io.BytesIO()
    d.save(buf)
    resp = applicant.post(f"/applications/{application_id}/documents",
                          files={"file": ("cv.docx", buf.getvalue(), DOCX)})
    assert (resp.status_code, resp.json()["detail"]["error"]) == (409, "application_closed")
