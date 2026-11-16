"""Acceptance test for S-11, compare shortlisted candidates (docs/design/S-11.md).

Written from AC-17 in backlog/backlog.md before any S-11 code existed. Not built yet, so the test
is skipped with a reason naming its AC. Do not delete or weaken it; remove the skip only when S-11
is built, with Aditya's approval.
"""
from __future__ import annotations

import uuid
from datetime import UTC, datetime
from fractions import Fraction

import pytest
from fastapi.testclient import TestClient

MANAGER = "manager.us@example.com"


def _interview_application(recruiter, posting_id: str, email: str, found: list[str]) -> str:
    """An application by `email` to the posting, scored from `found`, moved to Interview."""
    from conftest import TEST_PASSWORD
    from jobsboard.auth.admin import add_user, get_user_by_email
    from jobsboard.auth.models import Role
    from jobsboard.db.engine import transaction
    from jobsboard.db.scores import save_score
    from jobsboard.db.stores import SqlApplicationStore
    from jobsboard.scoring import score

    with transaction() as s:
        if get_user_by_email(s, email) is None:
            add_user(s, email, f"Candidate {email[:6]}", Role.APPLICANT, "us-nyc", TEST_PASSWORD)
        user = get_user_by_email(s, email)
        application_id = SqlApplicationStore(s).create(
            posting_id, user.id, frozen={"notice_ack_at": datetime.now(UTC)}).application_id
        result = score(["Java", "kdb+"], ["SQL"], found, w_req=Fraction("0.7"), w_pref=Fraction("0.3"))
        save_score(s, application_id, result, w_req=Fraction("0.7"), w_pref=Fraction("0.3"),
                   now=lambda: datetime.now(UTC))
    for stage in ("Screened", "Interview"):
        assert recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": stage}).status_code == 200
    return application_id


# AC-17: Given three applications for P are at Interview, When the hiring manager opens the
# comparison view for P, Then one view shows all three, each with fit score and matched and
# missing required skills.
@pytest.mark.skip(reason="AC-17: S-11 not built yet")
def test_ac17_comparison_shows_all_interview_candidates(sign_in):
    from jobsboard.api import app

    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": "Compare check", "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "required_skills": ["Java", "kdb+"], "preferred_skills": ["SQL"],
        "hiring_manager_email": MANAGER}).json()["posting_id"]
    # None of these three reports to the manager (S-11 D2 would hide them).
    ids = [
        _interview_application(recruiter, posting_id, "applicant.uk@example.com", ["Java", "kdb+"]),
        _interview_application(recruiter, posting_id, "applicant.ie@example.com", ["Java", "SQL"]),
        _interview_application(recruiter, posting_id, f"cmp-{uuid.uuid4().hex[:8]}@example.com", ["kdb+"]),
    ]

    manager = sign_in(TestClient(app), MANAGER)
    resp = manager.get(f"/postings/{posting_id}/comparison")
    assert resp.status_code == 200
    candidates = resp.json()["candidates"]
    assert sorted(c["application_id"] for c in candidates) == sorted(ids)
    by_id = {c["application_id"]: c for c in candidates}
    assert (by_id[ids[0]]["fit_score"], by_id[ids[0]]["matched_required"], by_id[ids[0]]["missing_required"]) == (
        70, ["Java", "kdb+"], [])
    assert (by_id[ids[1]]["fit_score"], by_id[ids[1]]["matched_required"], by_id[ids[1]]["missing_required"]) == (
        65, ["Java"], ["kdb+"])
    assert (by_id[ids[2]]["fit_score"], by_id[ids[2]]["matched_required"], by_id[ids[2]]["missing_required"]) == (
        35, ["kdb+"], ["Java"])
