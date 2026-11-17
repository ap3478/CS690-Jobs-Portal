"""Acceptance test for S-10, Withdrawn recorded separately from Rejected (docs/design/S-10.md).

Written from AC-16 in backlog/backlog.md before any S-10 code existed. Not built yet, so the test is
skipped with a reason naming its AC. Do not delete or weaken it; remove the skip only when S-10 is
built, with Aditya's approval.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


# AC-16: Given an application is at Interview, When it is recorded as withdrawn, Then the pipeline
# export lists it as Withdrawn and not as Rejected.
@pytest.mark.skip(reason="AC-16: S-10 not built yet")
@pytest.mark.parametrize("who", ["applicant", "recruiter"])  # A-21: either may record it
def test_ac16_withdrawn_listed_separately_from_rejected(sign_in, who):
    from conftest import acknowledged
    from jobsboard.api import app

    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": "Withdrawn check", "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["Java"]}).json()["posting_id"]
    applicant = sign_in(TestClient(app), "applicant.uk@example.com")
    application_id = applicant.post(f"/postings/{posting_id}/applications",
                                    json=acknowledged(applicant, posting_id)).json()["application_id"]
    for stage in ("Screened", "Interview"):
        assert recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": stage}).status_code == 200

    if who == "applicant":
        resp = applicant.post(f"/applications/{application_id}/withdraw")
    else:
        resp = recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": "Withdrawn"})
    assert (resp.status_code, resp.json()["stage"]) == (200, "Withdrawn")

    stages = recruiter.get(f"/postings/{posting_id}/pipeline").json()["stages"]
    assert application_id in stages["Withdrawn"]
    assert application_id not in stages["Rejected"]
