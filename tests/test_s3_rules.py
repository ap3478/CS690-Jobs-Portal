"""S-3 rules (docs/design/S-3.md §5 to §8), added by the build task. The acceptance tests are
AC-6 to AC-8 in tests/test_s3_ranking.py."""
from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from fractions import Fraction

import pytest
from fastapi.testclient import TestClient

from jobsboard.api import app
from jobsboard.ranking import (
    FLAG,
    Candidate,
    DuplicateApplication,
    InvalidFitScore,
    InvalidSkill,
    rank_applicants,
)

T0 = datetime(2026, 11, 16, 9, 0, tzinfo=UTC)


def C(app_id: str, skills: set[str], score: int, minutes: int | None = None) -> Candidate:
    return Candidate(app_id, frozenset(skills), score, None if minutes is None else T0 + timedelta(minutes=minutes))


def ids(ranked) -> list[str]:
    return [e.application_id for e in ranked]


# --- R1 to R6 -----------------------------------------------------------------------------------


def test_matching_ignores_case_and_outer_spaces_and_missing_is_sorted():
    (e,) = rank_applicants(frozenset({" java ", "kdb+", "Python"}), [C("a", {"JAVA"}, 50)])
    assert (e.meets_minimum, e.flag, e.missing_required) == (False, FLAG, ("kdb+", "Python"))


def test_required_skills_equal_after_normalizing_count_once():
    (e,) = rank_applicants(frozenset({"Java", "java "}), [C("a", set(), 10)])
    assert len(e.missing_required) == 1


def test_a_flagged_100_never_ranks_above_a_qualified_0():
    ranked = rank_applicants(frozenset({"Java"}), [C("flagged", set(), 100), C("ok", {"Java"}, 0)])
    assert ids(ranked) == ["ok", "flagged"]


def test_no_required_skills_means_everyone_meets_the_minimum():
    ranked = rank_applicants(frozenset(), [C("a", set(), 10), C("b", set(), 90)])
    assert ids(ranked) == ["b", "a"] and all(e.meets_minimum and e.flag is None for e in ranked)


def test_everyone_flagged_and_empty_input():
    ranked = rank_applicants(frozenset({"Go"}), [C("a", set(), 10), C("b", set(), 90)])
    assert ids(ranked) == ["b", "a"] and all(e.flag == FLAG for e in ranked)
    assert rank_applicants(frozenset({"Go"}), []) == []


def test_ties_go_to_the_earliest_applicant_then_application_id():
    """D5 (A-18, answers Q-6)."""
    ranked = rank_applicants(frozenset({"Java"}), [
        C("late", {"Java"}, 70, 30), C("early", {"Java"}, 70, 5), C("b-none", {"Java"}, 70),
        C("a-none", {"Java"}, 70), C("top", {"Java"}, 90, 60),
    ])
    assert ids(ranked) == ["top", "early", "late", "a-none", "b-none"]


def test_the_input_list_is_not_changed():
    candidates = [C("a", {"Java"}, 10), C("b", {"Java"}, 90)]
    before = list(candidates)
    rank_applicants(frozenset({"Java"}), candidates)
    assert candidates == before


# --- D3 validation ------------------------------------------------------------------------------


@pytest.mark.parametrize("score", [-1, 101, True, 50.0, "50"])
def test_bad_fit_scores_are_rejected_not_clamped(score):
    with pytest.raises(InvalidFitScore) as exc:
        rank_applicants(frozenset(), [C("ok", set(), 50), Candidate("bad", frozenset(), score)])
    assert (exc.value.application_id, exc.value.fit_score) == ("bad", score)


def test_duplicate_ids_and_empty_skills_are_rejected_in_list_order():
    with pytest.raises(DuplicateApplication) as dup:
        rank_applicants(frozenset(), [C("a", set(), 1), C("a", set(), 2)])
    assert dup.value.application_id == "a"
    with pytest.raises(InvalidSkill):
        rank_applicants(frozenset({"  "}), [])
    with pytest.raises(InvalidSkill):
        rank_applicants(frozenset(), [C("a", {" "}, 1)])
    assert issubclass(InvalidFitScore, ValueError) and issubclass(DuplicateApplication, ValueError)


# --- GET /postings/{id}/ranked (D4, D6) ---------------------------------------------------------


@pytest.fixture
def posting(sign_in):
    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": f"S-3 check {uuid.uuid4().hex[:6]}", "description": "x", "level": "Mid", "location": "NY",
        "office_id": "us-nyc", "required_skills": ["Java", "kdb+"], "preferred_skills": ["SQL"],
    }).json()["posting_id"]
    return recruiter, posting_id


def _application(posting_id: str, email: str, minutes: int, found: list[str] | None) -> str:
    """An application to `posting_id` applied at T0 + minutes, scored from `found` unless None."""
    from conftest import TEST_PASSWORD
    from jobsboard.auth.admin import add_user, get_user_by_email
    from jobsboard.auth.models import Role
    from jobsboard.db.engine import transaction
    from jobsboard.db.models import ApplicationRow
    from jobsboard.db.scores import save_score
    from jobsboard.db.stores import SqlApplicationStore
    from jobsboard.scoring import score

    with transaction() as s:
        if get_user_by_email(s, email) is None:
            add_user(s, email, "Ranked Person", Role.APPLICANT, "us-nyc", TEST_PASSWORD)
        user = get_user_by_email(s, email)
        application_id = SqlApplicationStore(s).create(posting_id, user.id, applied_at=T0 + timedelta(minutes=minutes),
                                                       frozen={"notice_ack_at": T0}).application_id
        if found is not None:
            result = score(["Java", "kdb+"], ["SQL"], found, w_req=Fraction("0.7"), w_pref=Fraction("0.3"))
            save_score(s, application_id, result, w_req=Fraction("0.7"), w_pref=Fraction("0.3"),
                       now=lambda: datetime.now(UTC))
        assert s.get(ApplicationRow, application_id).stage == "Applied"
    return application_id


def _email() -> str:
    return f"ranked-{uuid.uuid4().hex[:8]}@example.com"


def test_ranked_endpoint_orders_flags_and_puts_unscored_last(posting):
    recruiter, posting_id = posting
    flagged = _application(posting_id, _email(), 0, ["Java", "SQL"])          # 65, missing kdb+
    qualified = _application(posting_id, _email(), 10, ["Java", "kdb+"])      # 70
    tie_late = _application(posting_id, _email(), 20, ["Java", "kdb+"])       # 70, later
    unscored_late = _application(posting_id, _email(), 40, None)
    unscored_early = _application(posting_id, _email(), 30, None)

    resp = recruiter.get(f"/postings/{posting_id}/ranked")
    assert resp.status_code == 200
    body = resp.json()
    assert [e["application_id"] for e in body] == [qualified, tie_late, flagged, unscored_early, unscored_late]
    assert body[0] == {"application_id": qualified, "fit_score": 70, "meets_minimum": True, "flag": None,
                       "missing_required": []}
    assert (body[2]["flag"], body[2]["missing_required"]) == (FLAG, ["kdb+"])
    assert body[3] == {"application_id": unscored_early, "fit_score": None, "meets_minimum": None, "flag": None,
                       "missing_required": []}
    stages = recruiter.get(f"/postings/{posting_id}/pipeline").json()["stages"]
    assert set(stages["Applied"]) == {flagged, qualified, tie_late, unscored_late, unscored_early}


def test_rejected_applications_are_left_out(posting):
    recruiter, posting_id = posting
    kept = _application(posting_id, _email(), 0, ["Java"])
    rejected = _application(posting_id, _email(), 5, ["Java", "kdb+"])
    assert recruiter.post(f"/applications/{rejected}/stage", json={"to_stage": "Rejected"}).status_code == 200
    assert [e["application_id"] for e in recruiter.get(f"/postings/{posting_id}/ranked").json()] == [kept]


def test_ranked_endpoint_access_and_unknown_posting(posting, sign_in):
    _, posting_id = posting
    assert TestClient(app).get(f"/postings/{posting_id}/ranked").status_code == 401
    applicant = sign_in(TestClient(app), "applicant.us@example.com")
    assert applicant.get(f"/postings/{posting_id}/ranked").status_code == 403
    missing = sign_in(TestClient(app)).get("/postings/no-such-posting/ranked")
    assert (missing.status_code, missing.json()["detail"]["error"]) == (404, "posting_not_found")
