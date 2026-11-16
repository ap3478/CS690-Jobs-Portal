"""Acceptance tests for S-7, apply with my employee account (docs/design/S-7.md).

Written from AC-13 in backlog/backlog.md before any S-7 code existed. S-7 is not built yet,
so the test is skipped with a reason naming its AC. Do not delete or weaken it; remove the
skip only when S-7 is built.
"""
from __future__ import annotations

RECRUITER = "recruiter.uk@example.com"
EMPLOYEE = "applicant.uk@example.com"


# AC-13: Given an employee is signed in to the board, When they apply to a posting, Then the
# application appears in their applications list, and they were not asked to create a separate
# candidate account.
def test_ac13_employee_applies_with_own_account_and_sees_it_listed(sign_in):
    from fastapi.testclient import TestClient

    from conftest import acknowledged
    from jobsboard.api import app

    recruiter = sign_in(TestClient(app), RECRUITER)
    posting = recruiter.post("/postings", json={
        "title": "Data Analyst", "description": "Reporting for the risk team.",
        "level": "Mid (L3)", "location": "London", "office_id": "uk-lon",
        "required_skills": ["SQL"], "preferred_skills": [],
    }).json()

    employee = sign_in(TestClient(app), EMPLOYEE)
    me = employee.get("/auth/me").json()

    # One request with only the session and the privacy-notice acknowledgement (S-17): no candidate
    # account, no form to retype.
    applied = employee.post(f"/postings/{posting['posting_id']}/applications",
                            json=acknowledged(employee, posting["posting_id"]))
    assert applied.status_code == 201
    assert applied.json()["applicant_id"] == me["user_id"]
    assert applied.json()["stage"] == "Applied"

    mine = employee.get("/me/applications").json()["applications"]
    assert [a["application_id"] for a in mine if a["posting_id"] == posting["posting_id"]] == [
        applied.json()["application_id"]
    ]
