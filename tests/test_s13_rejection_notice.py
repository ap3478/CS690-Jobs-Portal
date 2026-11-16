"""Acceptance test for S-13, a rejection notice with the stage reached and whom to ask
(docs/design/S-13.md).

Written from AC-19 in backlog/backlog.md before any S-13 code existed. Not built yet, so the test is
skipped with a reason naming its AC. Do not delete or weaken it; remove the skip only when S-13 is
built, with Aditya's approval.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


# AC-19: Given an application is at Interview, When the recruiter moves it to Rejected, Then the
# applicant's view shows the label APPLICANT_STAGE_LABELS["Interview"] as the last stage reached and a
# named contact for feedback.
@pytest.mark.skip(reason="AC-19: S-13 not built yet")
def test_ac19_rejection_shows_stage_reached_and_contact(sign_in):
    from conftest import acknowledged
    from jobsboard import settings
    from jobsboard.api import app

    recruiter = sign_in(TestClient(app))  # recruiter.us@example.com, "Riley Recruiter"
    posting_id = recruiter.post("/postings", json={
        "title": "Rejection check", "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["Java"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), "applicant.uk@example.com")
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    for stage in ("Screened", "Interview", "Rejected"):
        assert recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": stage}).status_code == 200

    (mine,) = [a for a in applicant.get("/me/applications").json()["applications"]
               if a["application_id"] == application_id]
    assert mine["status"] == "Not progressing"
    assert mine["last_stage_reached"] == settings.APPLICANT_STAGE_LABELS["Interview"]
    assert mine["feedback_contact"] == {"display_name": "Riley Recruiter", "email": "recruiter.us@example.com"}
