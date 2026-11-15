"""S-4 rules (docs/design/S-4.md §4 to §8), added by the build task as §9 asks. The acceptance
test is in tests/test_s4_fit_score.py."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from fractions import Fraction

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from jobsboard import settings
from jobsboard.api import app
from jobsboard.db.engine import transaction
from jobsboard.db.scores import ScoreRow, save_score
from jobsboard.scoring import SCORER_VERSION, InvalidSkill, find_skills, score

W = {"w_req": settings.W_REQ, "w_pref": settings.W_PREF}


def _s(required, preferred, found):
    return score(required, preferred, found, **W)


# --- settings ---------------------------------------------------------------------------------


def test_weights_are_exact_fractions_from_a11():
    assert (settings.W_REQ, settings.W_PREF) == (Fraction(7, 10), Fraction(3, 10))


# --- R1 to R5 ---------------------------------------------------------------------------------


def test_ac9_example_scores_65():
    s = _s(["Java", "PostgreSQL"], ["Kubernetes"], {"Java", "Kubernetes"})
    assert s.fit_score == 65  # 100 * (0.7 * 1/2 + 0.3 * 1)
    assert (s.matched_required, s.missing_required) == (("Java",), ("PostgreSQL",))
    assert (s.matched_preferred, s.missing_preferred) == (("Kubernetes",), ())
    assert s.meets_minimum is False


def test_halves_round_up_exactly():
    # 1 of 2 required and 1 of 2 preferred: 100 * (0.35 + 0.15) = 50, exact.
    assert _s(["A", "B"], ["C", "D"], {"A", "C"}).fit_score == 50
    # 100 * (0.7 * 1/2 + 0.3 * 0) = 35; 0.7 * 2/3 + 0 = 46.67 -> 47; 0.3 * 1/2 + 0 = 15.
    assert _s(["A", "B"], ["C"], {"A"}).fit_score == 35
    assert _s(["A", "B", "C"], ["D"], {"A", "B"}).fit_score == 47
    # Exact halves round up (D1); Python's round() would give 70 and 84 (halves to even).
    assert score(["A"], ["B"], {"A"}, w_req=Fraction("0.705"), w_pref=Fraction("0.295")).fit_score == 71
    assert score(["A"], ["B"], {"A"}, w_req=Fraction("0.845"), w_pref=Fraction("0.155")).fit_score == 85


@pytest.mark.parametrize(
    ("required", "preferred", "expected"),
    [(["A"], ["B"], 0), (["A"], [], 30), ([], ["B"], 70), ([], [], 100)],
)
def test_no_skills_found(required, preferred, expected):
    assert _s(required, preferred, set()).fit_score == expected


def test_meets_minimum_only_when_no_required_skill_is_missing():
    assert _s(["Java", "SQL"], [], {"java", " sql "}).meets_minimum is True
    assert _s([], ["X"], set()).meets_minimum is True
    assert _s(["Java"], [], set()).meets_minimum is False


def test_matching_ignores_case_and_outer_spaces_and_keeps_the_posting_spelling():
    s = _s([" PostgreSQL "], ["Kubernetes"], {"postgresql", "KUBERNETES"})
    assert (s.matched_required, s.matched_preferred, s.fit_score) == (("PostgreSQL",), ("Kubernetes",), 100)


def test_repeats_count_once_and_a_skill_in_both_lists_counts_as_required():
    s = _s(["Java", "java", "SQL"], ["JAVA", "Go"], {"Java"})
    assert (s.matched_required, s.missing_required) == (("Java",), ("SQL",))
    assert (s.matched_preferred, s.missing_preferred) == ((), ("Go",))
    assert s.fit_score == 35  # 0.7 * 1/2 + 0.3 * 0/1


def test_every_posting_skill_is_in_exactly_one_list_in_posting_order():
    s = _s(["C", "A", "B"], ["Z", "Y"], {"B", "Z", "Unrelated"})
    assert (s.matched_required, s.missing_required) == (("B",), ("C", "A"))
    assert (s.matched_preferred, s.missing_preferred) == (("Z",), ("Y",))


def test_errors():
    with pytest.raises(InvalidSkill) as err:
        _s(["Java", "  "], [""], set())
    assert err.value.skill == "  "  # the first, required before preferred, as given
    with pytest.raises(ValueError):
        score(["A"], [], set(), w_req=Fraction("0.7"), w_pref=Fraction("0.2"))
    with pytest.raises(TypeError):
        _s(["Java"], [], "Java")
    assert _s(["Java"], [], {"", "  ", "Java"}).fit_score == 100  # empty found entries ignored


# --- R6 find_skills ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "skill", "found"),
    [
        ("JavaScript", "Java", False),
        ("JavaScript and Java", "Java", True),
        ("kdb+, C#,", "kdb+", True),
        ("kdb+, C#,", "C#", True),
        ("ASP.NET", ".NET", False),
        ("C+++", "C++", True),
        ("Java_8", "Java", False),
        ("machine\n  learning", "Machine Learning", True),
        ("Postgres", "PostgreSQL", False),
        ("java", "JAVA", True),
        ("Java.", "Java", True),
        ("(Java)", "Java", True),
        ("Javaé", "Java", False),
    ],
)
def test_find_skills_examples(text, skill, found):
    assert (skill.strip() in find_skills(text, [skill])) is found


def test_find_skills_returns_the_stripped_posting_spelling_and_checks_skills():
    assert find_skills("I use KUBERNETES daily", [" Kubernetes ", "Java"]) == frozenset({"Kubernetes"})
    with pytest.raises(InvalidSkill):
        find_skills("anything", ["Java", " "])


# --- save_score and the endpoint --------------------------------------------------------------


def test_saving_again_replaces_the_score(new_application):
    _, app_id = new_application()
    t = datetime(2026, 11, 16, 9, 0, tzinfo=UTC)
    with transaction() as s:
        save_score(s, app_id, _s(["Java"], [], set()), **W, now=lambda: t)
    with transaction() as s:
        save_score(s, app_id, _s(["Java"], [], {"Java"}), **W, now=lambda: t + timedelta(hours=1))
    with transaction() as s:
        count = select(func.count()).select_from(ScoreRow).where(ScoreRow.application_id == app_id)
        rows = s.execute(count).scalar_one()
        row = s.get(ScoreRow, app_id)
        assert (rows, row.fit_score, row.scorer_version) == (1, 100, SCORER_VERSION)


def test_endpoint_before_and_after_scoring(sign_in, new_application):
    posting_id, app_id = new_application()
    recruiter = sign_in(TestClient(app))

    before = recruiter.get(f"/applications/{app_id}").json()
    assert (before["posting_id"], before["stage"], before["fit_score"]) == (posting_id, "Applied", None)
    assert before["matched_required"] == before["missing_required"] == []
    assert before["weights"] is None and before["scorer_version"] is None and before["scored_at"] is None

    with transaction() as s:
        save_score(s, app_id, _s(["Java"], ["Go"], {"Java"}), **W,
                   now=lambda: datetime(2026, 11, 16, 9, 0, tzinfo=UTC))
    after = recruiter.get(f"/applications/{app_id}").json()
    assert (after["fit_score"], after["meets_minimum"], after["missing_preferred"]) == (70, True, ["Go"])
    assert after["weights"] == {"required": 0.7, "preferred": 0.3}
    assert (after["scorer_version"], after["scored_at"]) == ("s4-v1", "2026-11-16T09:00:00+00:00")


def test_endpoint_is_recruiter_only_and_404_for_unknown(sign_in, new_application):
    _, app_id = new_application("applicant.us@example.com")
    own = sign_in(TestClient(app), "applicant.us@example.com").get(f"/applications/{app_id}")
    assert (own.status_code, own.json()) == (403, {"detail": {"error": "forbidden"}})
    assert TestClient(app).get(f"/applications/{app_id}").status_code == 401
    missing = sign_in(TestClient(app)).get("/applications/not-a-real-id")
    assert missing.status_code == 404
    assert missing.json() == {"detail": {"error": "application_not_found", "application_id": "not-a-real-id"}}


def test_a_score_is_deleted_with_its_application(new_application):
    from jobsboard.db.models import ApplicationRow

    _, app_id = new_application()
    with transaction() as s:
        save_score(s, app_id, _s(["Java"], [], set()), **W, now=lambda: datetime.now(UTC))
    with transaction() as s:
        s.delete(s.get(ApplicationRow, app_id))
    with transaction() as s:
        assert s.get(ScoreRow, app_id) is None
