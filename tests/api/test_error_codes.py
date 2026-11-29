"""One test (at least) per error status code of E1 to E7 (docs/backend-design.md §3.1, §3.2).

Status codes: 401, 403, 404, 409, 422, 429. Each refused stage move also checks that the pipeline
is unchanged (INV-4). Expected values come from the contract table, not from the code.
"""
from __future__ import annotations

import uuid

from fastapi.testclient import TestClient


def _move(client, application_id: str, to_stage: object = None, body: dict | None = None):
    payload = body if body is not None else {"to_stage": to_stage}
    return client.post(f"/applications/{application_id}/stage", json=payload)


def _error(resp) -> str:
    detail = resp.json()["detail"]
    assert isinstance(detail, dict), resp.text
    return detail["error"]


def _is_fastapi_validation_list(resp) -> bool:
    # §3.1: a request FastAPI's validation rejects answers 422 with detail as a list of problems.
    detail = resp.json()["detail"]
    return isinstance(detail, list) and len(detail) > 0 and all("loc" in d and "msg" in d for d in detail)


# --- 401 -------------------------------------------------------------------------------------


# E1: 401 `invalid_credentials` (wrong email or password).
def test_401_login_wrong_password_invalid_credentials(api, test_password):
    resp = TestClient(api).post("/auth/login", json={
        "email": "recruiter.us@example.com", "password": test_password + "-wrong"})
    assert resp.status_code == 401
    assert _error(resp) == "invalid_credentials"


# E5: 401 `not_signed_in`. INV-11 (only a signed-in recruiter moves a stage); INV-4 (no change).
def test_401_stage_move_signed_out(api, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    app_id = apply(applicant_client(), p)
    before = pipeline(p)

    resp = _move(TestClient(api), app_id, "Screened")

    assert resp.status_code == 401
    assert resp.json() == {"detail": {"error": "not_signed_in"}}  # S-1 D5
    assert pipeline(p) == before  # INV-4


# E6: 401 `not_signed_in`. INV-11.
def test_401_pipeline_signed_out(api, posting):
    p = posting(["Java"])
    resp = TestClient(api).get(f"/postings/{p}/pipeline")
    assert resp.status_code == 401
    assert _error(resp) == "not_signed_in"


# E7: 401 `not_signed_in`. INV-11.
def test_401_ranked_signed_out(api, posting):
    p = posting(["Java"])
    resp = TestClient(api).get(f"/postings/{p}/ranked")
    assert resp.status_code == 401
    assert _error(resp) == "not_signed_in"


# --- 403 -------------------------------------------------------------------------------------


# E5: 403 `forbidden` for another role. INV-11; INV-4 (no change).
def test_403_stage_move_as_applicant(applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    applicant = applicant_client()
    app_id = apply(applicant, p)
    before = pipeline(p)

    resp = _move(applicant, app_id, "Screened")

    assert resp.status_code == 403
    assert resp.json() == {"detail": {"error": "forbidden"}}  # S-1 D5
    assert pipeline(p) == before  # INV-4


# E6: 403 `forbidden`. INV-11.
def test_403_pipeline_as_applicant(applicant_client, posting):
    p = posting(["Java"])
    resp = applicant_client().get(f"/postings/{p}/pipeline")
    assert resp.status_code == 403
    assert _error(resp) == "forbidden"


# E7: 403 `forbidden`. INV-11.
def test_403_ranked_as_applicant(applicant_client, posting):
    p = posting(["Java"])
    resp = applicant_client().get(f"/postings/{p}/ranked")
    assert resp.status_code == 403
    assert _error(resp) == "forbidden"


# --- 404 -------------------------------------------------------------------------------------


# E5: 404 `application_not_found` with `application_id`. INV-4: nothing else changes.
def test_404_stage_move_unknown_application(recruiter, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    apply(applicant_client(), p)
    before = pipeline(p)
    missing = uuid.uuid4().hex

    resp = _move(recruiter, missing, "Screened")

    assert resp.status_code == 404
    assert resp.json() == {"detail": {"error": "application_not_found", "application_id": missing}}
    assert pipeline(p) == before  # INV-4


# E7: 404 `posting_not_found` with `posting_id`.
def test_404_ranked_unknown_posting(recruiter):
    missing = uuid.uuid4().hex
    resp = recruiter.get(f"/postings/{missing}/ranked")
    assert resp.status_code == 404
    assert resp.json()["detail"]["error"] == "posting_not_found"
    assert resp.json()["detail"]["posting_id"] == missing


# --- 409 -------------------------------------------------------------------------------------


# E5: 409 `invalid_transition`; a move to the same stage is not in allowed_next (INV-3). INV-4.
def test_409_stage_move_same_stage_invalid_transition(recruiter, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    app_id = apply(applicant_client(), p)
    before = pipeline(p)

    resp = _move(recruiter, app_id, "Applied")

    assert resp.status_code == 409
    assert resp.json() == {"detail": {"error": "invalid_transition", "from_stage": "Applied", "to_stage": "Applied"}}
    assert pipeline(p) == before  # INV-4


# E4: 409 `already_applied` with `application_id`. INV-6 (at most one application per posting).
def test_409_second_apply_already_applied(applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    applicant = applicant_client()
    app_id = apply(applicant, p)
    notice = applicant.get(f"/postings/{p}/privacy-notice").json()

    resp = applicant.post(f"/postings/{p}/applications", json={
        "notice_acknowledged": True, "notice_version": notice["notice_version"]})

    assert resp.status_code == 409
    assert resp.json()["detail"]["error"] == "already_applied"
    assert resp.json()["detail"]["application_id"] == app_id
    stages = pipeline(p)
    assert [i for ids in stages.values() for i in ids] == [app_id]  # INV-4, INV-6


# --- 422 -------------------------------------------------------------------------------------


# E5: 422 for an inexact stage name (S-1 D1: exact, case-sensitive; INV-1), not 409, since the
# request model runs before any logic (§3.2 error order). INV-4.
def test_422_stage_move_inexact_name_screened_lowercase(recruiter, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    app_id = apply(applicant_client(), p)
    before = pipeline(p)

    resp = _move(recruiter, app_id, "screened")

    assert resp.status_code == 422
    assert _is_fastapi_validation_list(resp)
    assert pipeline(p) == before  # INV-4


# E5: 422 for an unknown stage name (INV-1), not 409. INV-4.
def test_422_stage_move_unknown_stage_hired(recruiter, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    app_id = apply(applicant_client(), p)
    before = pipeline(p)

    resp = _move(recruiter, app_id, "Hired")

    assert resp.status_code == 422
    assert _is_fastapi_validation_list(resp)
    assert pipeline(p) == before  # INV-4


# E5: 422 for a missing `to_stage`. INV-4.
def test_422_stage_move_missing_to_stage(recruiter, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    app_id = apply(applicant_client(), p)
    before = pipeline(p)

    resp = _move(recruiter, app_id, body={})

    assert resp.status_code == 422
    assert _is_fastapi_validation_list(resp)
    assert pipeline(p) == before  # INV-4


# E2: 422 `invalid_posting` with `field` and `reason` for a blank title.
def test_422_create_posting_blank_title_invalid_posting(recruiter):
    resp = recruiter.post("/postings", json={
        "title": "   ", "description": "Blank title.", "level": "Mid", "location": "New York",
        "office_id": "us-nyc", "required_skills": ["Java"], "preferred_skills": []})
    assert resp.status_code == 422
    detail = resp.json()["detail"]
    assert detail["error"] == "invalid_posting"
    assert detail["field"] == "title"
    assert "reason" in detail


# --- 429 -------------------------------------------------------------------------------------


# E1: 3 failures lock the address for 15 minutes; then 429 `too_many_attempts` with
# `retry_after_seconds` and a `Retry-After` header. A fresh account is used so seeded accounts
# are never locked (the root conftest also clears login_attempts around each test).
def test_429_login_locked_after_three_failures(api, test_password):
    from jobsboard.auth.admin import add_user
    from jobsboard.auth.models import Role
    from jobsboard.db.engine import transaction

    email = f"api-lock-{uuid.uuid4().hex[:12]}@example.com"
    with transaction() as s:
        add_user(s, email, "API lock test", Role.APPLICANT, "us-nyc", test_password)
    client = TestClient(api)

    for _ in range(3):
        wrong = client.post("/auth/login", json={"email": email, "password": "not-the-password"})
        assert wrong.status_code == 401
        assert _error(wrong) == "invalid_credentials"

    # Fourth attempt, even with the right password: the address is locked.
    resp = client.post("/auth/login", json={"email": email, "password": test_password})

    assert resp.status_code == 429
    detail = resp.json()["detail"]
    assert detail["error"] == "too_many_attempts"
    assert isinstance(detail["retry_after_seconds"], int)
    assert 0 < detail["retry_after_seconds"] <= 15 * 60
    assert resp.headers["Retry-After"] == str(detail["retry_after_seconds"])
