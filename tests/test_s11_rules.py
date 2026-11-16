"""S-11 rules (docs/design/S-11.md §4 to §7), added by the build task. The acceptance test is AC-17
in tests/test_s11_compare.py."""
from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from fractions import Fraction

import pytest
from fastapi.testclient import TestClient

from conftest import TEST_PASSWORD
from jobsboard.api import app
from jobsboard.auth.admin import add_user, get_user_by_email
from jobsboard.auth.models import Role
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.scores import save_score
from jobsboard.db.stores import SqlApplicationStore
from jobsboard.scoring import score

MANAGER = "manager.us@example.com"  # applicant.us@example.com reports to this manager (seed)
T0 = datetime(2026, 11, 16, 9, 0, tzinfo=UTC)
NOT_A_MANAGER = {"detail": {"error": "invalid_posting", "field": "hiring_manager_email",
                            "reason": "not a hiring manager"}}


def _posting(recruiter, manager: str | None = MANAGER) -> str:
    body = {"title": f"S-11 rule {uuid.uuid4().hex[:6]}", "description": "x", "level": "Mid", "location": "NY",
            "office_id": "us-nyc", "required_skills": ["Java", "kdb+"], "preferred_skills": ["SQL"]}
    if manager is not None:
        body["hiring_manager_email"] = manager
    resp = recruiter.post("/postings", json=body)
    assert resp.status_code == 201, resp.json()
    return resp.json()["posting_id"]


def _candidate(posting_id: str, email: str, *, stage: str = "Interview", found: list[str] | None = None,
               minutes: int = 0, name: str = "Pat Candidate") -> str:
    with transaction() as s:
        if get_user_by_email(s, email) is None:
            add_user(s, email, name, Role.APPLICANT, "us-nyc", TEST_PASSWORD)
        user = get_user_by_email(s, email)
        application_id = SqlApplicationStore(s).create(
            posting_id, user.id, applied_at=T0 + timedelta(minutes=minutes),
            frozen={"notice_ack_at": T0}).application_id
        s.get(ApplicationRow, application_id).stage = stage
        if found is not None:
            result = score(["Java", "kdb+"], ["SQL"], found, w_req=Fraction("0.7"), w_pref=Fraction("0.3"))
            save_score(s, application_id, result, w_req=Fraction("0.7"), w_pref=Fraction("0.3"),
                       now=lambda: datetime.now(UTC))
    return application_id


def _email() -> str:
    return f"s11-{uuid.uuid4().hex[:8]}@example.com"


@pytest.fixture
def recruiter(sign_in):
    return sign_in(TestClient(app))


@pytest.fixture
def manager(sign_in):
    return sign_in(TestClient(app), MANAGER)


def _ids(view: dict) -> list[str]:
    return [c["application_id"] for c in view["candidates"]]


# --- assigning the manager (§4) -----------------------------------------------------------------


def test_assign_on_create_shows_to_recruiters_only(recruiter, sign_in):
    posting_id = _posting(recruiter)
    shown = recruiter.get(f"/postings/{posting_id}").json()["hiring_manager"]
    with transaction() as s:
        manager_id = get_user_by_email(s, MANAGER).id
    assert shown == {"user_id": manager_id, "display_name": "Morgan Manager"}
    applicant = sign_in(TestClient(app), "applicant.uk@example.com")
    assert "hiring_manager" not in applicant.get(f"/postings/{posting_id}").json()
    board = recruiter.get("/postings").json()["postings"]
    assert all("hiring_manager" not in p for p in board)


def test_put_sets_changes_and_clears(recruiter):
    posting_id = _posting(recruiter, manager=None)
    assert recruiter.get(f"/postings/{posting_id}").json()["hiring_manager"] is None
    url = f"/postings/{posting_id}/hiring-manager"
    set_ = recruiter.put(url, json={"hiring_manager_email": "  Manager.US@example.com "})
    assert set_.status_code == 200 and set_.json()["hiring_manager"]["display_name"] == "Morgan Manager"
    cleared = recruiter.put(url, json={"hiring_manager_email": None})
    assert cleared.status_code == 200 and cleared.json()["hiring_manager"] is None
    assert recruiter.put(url, json={}).status_code == 422  # the key is required


@pytest.mark.parametrize("email", ["nobody@example.com", "applicant.us@example.com", "recruiter.uk@example.com"])
def test_an_unusable_email_is_the_same_422(recruiter, email):
    posting_id = _posting(recruiter, manager=None)
    resp = recruiter.put(f"/postings/{posting_id}/hiring-manager", json={"hiring_manager_email": email})
    assert (resp.status_code, resp.json()) == (422, NOT_A_MANAGER)
    created = recruiter.post("/postings", json={
        "title": "x", "description": "x", "level": "Mid", "location": "NY", "office_id": "us-nyc",
        "hiring_manager_email": email})
    assert (created.status_code, created.json()) == (422, NOT_A_MANAGER)


def test_put_check_order_and_closed_postings(recruiter, manager):
    posting_id = _posting(recruiter, manager=None)
    url = f"/postings/{posting_id}/hiring-manager"
    assert TestClient(app).put(url, json={"hiring_manager_email": None}).status_code == 401
    assert manager.put(url, json={"hiring_manager_email": "nobody@example.com"}).status_code == 403
    missing = recruiter.put("/postings/no-such-posting/hiring-manager", json={"hiring_manager_email": "nobody@x.com"})
    assert (missing.status_code, missing.json()["detail"]["error"]) == (404, "posting_not_found")
    recruiter.post(f"/postings/{posting_id}/close")
    assert recruiter.put(url, json={"hiring_manager_email": MANAGER}).status_code == 200


# --- access to the view (§4, R4) ----------------------------------------------------------------


def test_who_may_open_the_comparison(recruiter, manager, sign_in):
    assigned = _posting(recruiter)
    unassigned = _posting(recruiter, manager=None)
    assert TestClient(app).get(f"/postings/{assigned}/comparison").status_code == 401
    applicant = sign_in(TestClient(app), "applicant.uk@example.com")
    assert applicant.get(f"/postings/{assigned}/comparison").status_code == 403
    assert manager.get(f"/postings/{assigned}/comparison").status_code == 200
    assert recruiter.get(f"/postings/{unassigned}/comparison").status_code == 200
    hidden = manager.get(f"/postings/{unassigned}/comparison")
    real_missing = manager.get("/postings/no-such-posting/comparison")
    assert hidden.status_code == real_missing.status_code == 404
    assert hidden.json() == {"detail": {"error": "posting_not_found", "posting_id": unassigned}}
    assert real_missing.json() == {"detail": {"error": "posting_not_found", "posting_id": "no-such-posting"}}


def test_a_reassigned_manager_loses_access(recruiter, manager, sign_in):
    other_email = _email()
    with transaction() as s:
        add_user(s, other_email, "Other Manager", Role.HIRING_MANAGER, "us-nyc", TEST_PASSWORD)
    posting_id = _posting(recruiter)
    recruiter.put(f"/postings/{posting_id}/hiring-manager", json={"hiring_manager_email": other_email})
    assert manager.get(f"/postings/{posting_id}/comparison").status_code == 404
    assert sign_in(TestClient(app), other_email).get(f"/postings/{posting_id}/comparison").status_code == 200


def test_managers_keep_403_everywhere_else(recruiter, manager):
    posting_id = _posting(recruiter)
    app_id = _candidate(posting_id, _email(), found=["Java"])
    for url in (f"/postings/{posting_id}/pipeline", f"/postings/{posting_id}/ranked", f"/applications/{app_id}",
                f"/applications/{app_id}/workflow"):
        assert manager.get(url).status_code == 403, url


# --- R1 shortlist, R2 own reports, R3 fields, R5 order ------------------------------------------


def test_only_interview_and_offer_and_not_being_erased(recruiter, manager):
    posting_id = _posting(recruiter)
    interview = _candidate(posting_id, _email(), stage="Interview", found=["Java"])
    offer = _candidate(posting_id, _email(), stage="Offer", found=["Java"])
    for stage in ("Applied", "Screened", "Rejected"):
        _candidate(posting_id, _email(), stage=stage, found=["Java"])
    erasing = _candidate(posting_id, _email(), stage="Interview", found=["Java"])
    with transaction() as s:
        s.get(ApplicationRow, erasing).erasure_requested_at = datetime.now(UTC)
    view = manager.get(f"/postings/{posting_id}/comparison").json()
    assert sorted(_ids(view)) == sorted([interview, offer])
    assert {c["stage"] for c in view["candidates"]} == {"Interview", "Offer"}


def test_a_manager_never_sees_their_own_reports(recruiter, manager):
    posting_id = _posting(recruiter)
    other = _candidate(posting_id, _email(), found=["Java"])
    own = _candidate(posting_id, "applicant.us@example.com", found=["Java", "kdb+"])  # reports to MANAGER
    view = manager.get(f"/postings/{posting_id}/comparison").json()
    assert (_ids(view), view["hidden_count"]) == ([other], 1)
    as_recruiter = recruiter.get(f"/postings/{posting_id}/comparison").json()
    assert (set(_ids(as_recruiter)), as_recruiter["hidden_count"]) == ({other, own}, 0)


def test_every_shortlisted_candidate_hidden(recruiter, manager):
    posting_id = _posting(recruiter)
    _candidate(posting_id, "applicant.us@example.com")  # unscored, still counted
    view = manager.get(f"/postings/{posting_id}/comparison").json()
    assert (view["candidates"], view["hidden_count"]) == ([], 1)


def test_fields_order_and_unscored_last(recruiter, manager):
    posting_id = _posting(recruiter)
    flagged = _candidate(posting_id, _email(), found=["Java", "SQL"], minutes=0, name="Flagged Person")  # 65
    late_tie = _candidate(posting_id, _email(), found=["Java", "kdb+"], minutes=20)  # 70
    early_tie = _candidate(posting_id, _email(), found=["Java", "kdb+"], minutes=10)  # 70
    unscored_late = _candidate(posting_id, _email(), minutes=40)
    unscored_early = _candidate(posting_id, _email(), minutes=30)
    view = manager.get(f"/postings/{posting_id}/comparison").json()
    assert _ids(view) == [early_tie, late_tie, flagged, unscored_early, unscored_late]
    assert (view["title"].startswith("S-11 rule"), view["required_skills"], view["preferred_skills"]) == (
        True, ["Java", "kdb+"], ["SQL"])
    third = view["candidates"][2]
    assert third == {
        "application_id": flagged, "display_name": "Flagged Person", "stage": "Interview", "fit_score": 65,
        "meets_minimum": False, "flag": "Does not meet minimum", "matched_required": ["Java"],
        "missing_required": ["kdb+"], "matched_preferred": ["SQL"], "missing_preferred": [],
        "explanation": None}  # S-12 D3; scores stored directly here, so Narrator has not run
    assert view["candidates"][3] == {
        "application_id": unscored_early, "display_name": "Pat Candidate", "stage": "Interview", "fit_score": None,
        "meets_minimum": None, "flag": None, "matched_required": [], "missing_required": [],
        "matched_preferred": [], "missing_preferred": [], "explanation": None}  # S-12 D3


def test_the_view_writes_nothing(recruiter, manager):
    from sqlalchemy import text

    posting_id = _posting(recruiter)
    _candidate(posting_id, _email(), found=["Java"])
    tables = ("applications", "scores", "postings", "users")

    def counts() -> list[int]:
        with transaction() as s:
            return [s.execute(text(f"SELECT count(*) FROM {t}")).scalar_one() for t in tables]

    before = counts()
    manager.get(f"/postings/{posting_id}/comparison")
    recruiter.get(f"/postings/{posting_id}/comparison")
    assert counts() == before
