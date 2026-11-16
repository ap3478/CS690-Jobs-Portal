"""Acceptance test for S-2, see my application's current stage (docs/design/S-2.md).

Written from AC-5 in backlog/backlog.md before any S-2 code existed. Not built yet, so the test is
skipped with a reason naming its AC. Do not delete or weaken it; remove the skip only when S-2 is
built, with Aditya's approval.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


# AC-5: Given the recruiter has moved the applicant's application to Interview, When the applicant
# opens their applications list, Then the application shows the label
# APPLICANT_STAGE_LABELS["Interview"], not "Submitted".
@pytest.mark.skip(reason="AC-5: S-2 not built yet")
def test_ac5_applicant_sees_interviewing_not_submitted(sign_in):
    from conftest import acknowledged
    from jobsboard import settings
    from jobsboard.api import app

    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": "Status check", "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["Java"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), "applicant.uk@example.com")
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    for stage in ("Screened", "Interview"):
        assert recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": stage}).status_code == 200

    (mine,) = [a for a in applicant.get("/me/applications").json()["applications"]
               if a["application_id"] == application_id]
    assert mine["status"] == settings.APPLICANT_STAGE_LABELS["Interview"] == "Interviewing"
    assert mine["status"] != "Submitted"
