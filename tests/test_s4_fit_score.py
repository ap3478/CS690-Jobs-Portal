"""Acceptance tests for S-4, fit score (docs/design/S-4.md).

Written from AC-9 in backlog/backlog.md before any S-4 code existed. S-4 is not built yet (and
needs S-6 and S-7), so the test is skipped with a reason naming its AC. Do not delete or weaken
it; remove the skip only when S-4 is built.

Every step uses designed interfaces: S-6 `POST /postings`, S-7 apply, `jobsboard.scoring`
(`find_skills`, `score`), `jobsboard.db.scores.save_score` (the function Gauge calls; tests may
call it directly, S-4 §4) and `GET /applications/{id}`.
"""
from __future__ import annotations

from datetime import UTC, datetime

RECRUITER = "recruiter.us@example.com"
APPLICANT = "applicant.us@example.com"
RESUME = "Backend developer. Seven years of Java services; ran our Kubernetes clusters."


# AC-9: Given posting P requires {Java, PostgreSQL} and prefers {Kubernetes}; a resume lists Java
# and Kubernetes, When the recruiter opens that application, Then it shows matched required:
# Java; missing required: PostgreSQL; matched preferred: Kubernetes; and a fit score from 0 to 100.
def test_ac9_application_shows_matched_missing_and_fit_score(sign_in):
    from fastapi.testclient import TestClient

    from conftest import acknowledged
    from jobsboard import settings
    from jobsboard.api import app
    from jobsboard.db.engine import transaction
    from jobsboard.db.scores import save_score
    from jobsboard.scoring import find_skills, score

    required, preferred = ["Java", "PostgreSQL"], ["Kubernetes"]

    # Given: posting P, and an application to it whose resume lists Java and Kubernetes.
    recruiter = sign_in(TestClient(app), RECRUITER)
    posting = recruiter.post("/postings", json={
        "title": "Backend Engineer", "description": "Services for the trading desk.",
        "level": "Senior", "location": "New York", "office_id": "us-nyc",
        "required_skills": required, "preferred_skills": preferred,
    }).json()
    applicant = sign_in(TestClient(app), APPLICANT)
    ack = acknowledged(applicant, posting["posting_id"])  # S-17
    application_id = applicant.post(f"/postings/{posting['posting_id']}/applications",
                                    json=ack).json()["application_id"]

    found = find_skills(RESUME, required + preferred)
    assert found == frozenset({"Java", "Kubernetes"})
    s = score(required, preferred, found, w_req=settings.W_REQ, w_pref=settings.W_PREF)
    with transaction() as session:
        save_score(session, application_id, s, w_req=settings.W_REQ, w_pref=settings.W_PREF,
                   now=lambda: datetime.now(UTC))

    # When the recruiter opens that application.
    shown = recruiter.get(f"/applications/{application_id}").json()

    # Then.
    assert shown["matched_required"] == ["Java"]
    assert shown["missing_required"] == ["PostgreSQL"]
    assert shown["matched_preferred"] == ["Kubernetes"]
    assert 0 <= shown["fit_score"] <= 100
