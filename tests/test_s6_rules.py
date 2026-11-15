"""S-6 rules (docs/design/S-6.md §5 to §8), added by the build task as §9 asks. Unit and HTTP
tests; the acceptance tests are in tests/test_s6_postings.py."""
from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from jobsboard.api import app, get_clock
from jobsboard.db.engine import transaction
from jobsboard.db.postings import PostingRow
from jobsboard.postings import InvalidPosting, make_draft, normalize_skills

RECRUITER = "recruiter.us@example.com"
APPLICANT = "applicant.us@example.com"


def _job(**changes) -> dict:
    job = {
        "title": "Platform Engineer", "description": "Run the data services.\nOn call one week in six.",
        "level": "Senior", "location": "London, hybrid", "office_id": "uk-lon",
        "required_skills": ["Java"], "preferred_skills": ["Kubernetes"],
    }
    job.update(changes)
    return job


def _draft(**changes):
    j = _job(**changes)
    return make_draft(j["title"], j["description"], j["level"], j["location"], j["office_id"],
                      j["required_skills"], j["preferred_skills"])


def _reason(**changes) -> tuple[str, str]:
    with pytest.raises(InvalidPosting) as err:
        _draft(**changes)
    return err.value.field, err.value.reason


@pytest.fixture
def recruiter(sign_in) -> TestClient:
    return sign_in(TestClient(app), RECRUITER)


@pytest.fixture
def clock():
    """A controllable clock for the API (S-6 D8)."""
    state = {"t": datetime(2026, 11, 16, 9, 0, tzinfo=UTC)}
    app.dependency_overrides[get_clock] = lambda: (lambda: state["t"])
    yield state
    app.dependency_overrides.pop(get_clock, None)


def _after_every_posting() -> datetime:
    """A time later than any posting already in the test database, so a test's postings are
    the newest on the board however many earlier runs left postings behind."""
    with transaction() as s:
        latest = s.execute(select(func.max(PostingRow.created_at))).scalar_one()
    return (latest or datetime(2026, 1, 1, tzinfo=UTC)) + timedelta(days=1)


def _count_postings() -> int:
    with transaction() as s:
        return s.execute(select(func.count()).select_from(PostingRow)).scalar_one()


# --- §5 field rules and D7 reasons -------------------------------------------------------


def test_values_are_stored_stripped():
    d = _draft(title="  Platform Engineer  ", level=" Senior ", required_skills=[" Java "])
    assert (d.title, d.level, d.required_skills) == ("Platform Engineer", "Senior", ("Java",))


@pytest.mark.parametrize(
    ("field", "limit"), [("title", 200), ("description", 10_000), ("level", 50), ("location", 100)]
)
def test_length_limits_are_inclusive(field, limit):
    assert getattr(_draft(**{field: "x" * limit}), field) == "x" * limit
    assert _reason(**{field: "x" * (limit + 1)}) == (field, f"too long (max {limit})")


@pytest.mark.parametrize("field", ["title", "description", "level", "location"])
def test_empty_after_strip_is_refused(field):
    assert _reason(**{field: "   "}) == (field, "empty")


def test_line_breaks_only_in_the_description():
    assert "\n" in _draft(description="Line one\nLine two\r\nLine three").description
    assert _reason(title="Platform\nEngineer") == ("title", "control characters")
    assert _reason(description="Tab\there") == ("description", "control characters")
    assert _reason(location="London\x00") == ("location", "control characters")


def test_skill_list_rules_and_reasons():
    assert _reason(required_skills=["x"] * 31) == ("required_skills", "too many (max 30)")
    assert _reason(required_skills=["Java", "  "]) == ("required_skills", "item 1: empty")
    assert _reason(preferred_skills=["k" * 51]) == ("preferred_skills", "item 0: too long (max 50)")
    assert _reason(preferred_skills=["Go\tLang"]) == ("preferred_skills", "item 0: control characters")
    assert len(_draft(required_skills=[f"s{i}" for i in range(30)]).required_skills) == 30


def test_the_30_limit_counts_skills_as_sent():
    skills = [f"s{i}" for i in range(29)] + ["Java", " java "]  # 31 sent, 30 after removing repeats
    assert _reason(required_skills=skills) == ("required_skills", "too many (max 30)")


# --- R2 and R3 skills ----------------------------------------------------------------------


def test_repeats_are_kept_once_with_the_first_spelling():
    assert normalize_skills([" Java ", "PostgreSQL", "java", "JAVA", "postgresql"]) == ("Java", "PostgreSQL")


def test_no_unicode_normalization_or_inner_space_collapsing():
    assert normalize_skills(["Machine Learning", "Machine  Learning"]) == ("Machine Learning", "Machine  Learning")


def test_a_skill_in_both_lists_is_refused_naming_the_first_preferred_one():
    reason = _reason(required_skills=["Java", "SQL"], preferred_skills=["Go", " sql ", "JAVA"])
    assert reason == ("preferred_skills", "also required: sql")


def test_validation_follows_field_order():
    assert _reason(title="", description="", required_skills=["  "]) == ("title", "empty")
    assert _reason(level="", required_skills=["  "]) == ("level", "empty")


# --- HTTP: §4 responses, R1, R4, R6, R7, D5 ------------------------------------------------


def test_created_posting_has_every_field(recruiter):
    resp = recruiter.post("/postings", json=_job(extra_field="ignored"))
    assert resp.status_code == 201
    p = resp.json()
    assert len(p["posting_id"]) == 32
    assert (p["office_id"], p["office_name"], p["status"], p["closed_at"]) == ("uk-lon", "London", "open", None)
    assert (p["required_skills"], p["preferred_skills"]) == (["Java"], ["Kubernetes"])
    assert p["created_at"].endswith("+00:00")
    assert "created_by" not in p and "location" not in resp.headers


def test_skill_lists_default_to_empty(recruiter):
    body = _job()
    del body["required_skills"], body["preferred_skills"]
    p = recruiter.post("/postings", json=body).json()
    assert (p["required_skills"], p["preferred_skills"]) == ([], [])


@pytest.mark.parametrize("change", [{"title": None}, {"title": 5}, {"required_skills": ["Java", 3]}])
def test_wrong_types_get_fastapis_422(recruiter, change):
    resp = recruiter.post("/postings", json=_job(**change))
    assert resp.status_code == 422
    assert isinstance(resp.json()["detail"], list)  # FastAPI's own shape, not invalid_posting


def test_rule_errors_come_before_the_office_404(recruiter):
    before = _count_postings()
    bad_rule = recruiter.post("/postings", json=_job(title="", office_id="no-such-office"))
    assert bad_rule.status_code == 422
    assert bad_rule.json() == {"detail": {"error": "invalid_posting", "field": "title", "reason": "empty"}}
    unknown = recruiter.post("/postings", json=_job(office_id="no-such-office"))
    assert unknown.status_code == 404
    assert unknown.json() == {"detail": {"error": "office_not_found", "office_id": "no-such-office"}}
    assert _count_postings() == before  # R6


def test_sign_in_and_role_come_before_body_validation(sign_in):
    signed_out = TestClient(app).post("/postings", json={"title": 5})
    assert (signed_out.status_code, signed_out.json()) == (401, {"detail": {"error": "not_signed_in"}})
    applicant = sign_in(TestClient(app), APPLICANT)
    wrong_role = applicant.post("/postings", json={"title": 5})
    assert (wrong_role.status_code, wrong_role.json()) == (403, {"detail": {"error": "forbidden"}})
    assert applicant.post(f"/postings/{uuid.uuid4().hex}/close").status_code == 403
    assert TestClient(app).get("/postings").status_code == 401


def test_board_lists_only_open_postings_newest_first(recruiter, clock, sign_in):
    clock["t"] = _after_every_posting()
    older = recruiter.post("/postings", json=_job(title="Older")).json()
    clock["t"] += timedelta(minutes=1)
    newer = recruiter.post("/postings", json=_job(title="Newer")).json()
    closed = recruiter.post("/postings", json=_job(title="Closed")).json()
    recruiter.post(f"/postings/{closed['posting_id']}/close")

    board = sign_in(TestClient(app), APPLICANT).get("/postings").json()["postings"]
    ids = [p["posting_id"] for p in board]
    assert ids[:2] == [newer["posting_id"], older["posting_id"]]
    assert closed["posting_id"] not in ids
    assert set(board[0]) == {"posting_id", "title", "level", "location", "office_id", "office_name", "created_at"}


def test_ties_on_created_at_are_ordered_by_posting_id(recruiter, clock, sign_in):
    clock["t"] = _after_every_posting()
    a = recruiter.post("/postings", json=_job(title="Tie A")).json()["posting_id"]
    b = recruiter.post("/postings", json=_job(title="Tie B")).json()["posting_id"]
    board = sign_in(TestClient(app), APPLICANT).get("/postings").json()["postings"]
    assert [p["posting_id"] for p in board[:2]] == sorted([a, b])


def test_closing_keeps_the_first_time_and_detail_still_shows_it(recruiter, clock, sign_in):
    p = recruiter.post("/postings", json=_job()).json()
    first = recruiter.post(f"/postings/{p['posting_id']}/close").json()
    clock["t"] += timedelta(hours=1)
    again = recruiter.post(f"/postings/{p['posting_id']}/close")
    assert again.status_code == 200
    assert (first["status"], again.json()["closed_at"]) == ("closed", first["closed_at"])
    detail = sign_in(TestClient(app), APPLICANT).get(f"/postings/{p['posting_id']}")
    assert (detail.status_code, detail.json()["status"]) == (200, "closed")


def test_any_recruiter_may_close_any_posting(recruiter, sign_in):
    p = recruiter.post("/postings", json=_job()).json()
    other = sign_in(TestClient(app), "recruiter.uk@example.com")
    assert other.post(f"/postings/{p['posting_id']}/close").json()["status"] == "closed"


@pytest.mark.parametrize("posting_id", [uuid.uuid4().hex, "not-a-uuid"])
def test_unknown_or_malformed_ids_are_404(recruiter, posting_id):
    for resp in (recruiter.get(f"/postings/{posting_id}"), recruiter.post(f"/postings/{posting_id}/close")):
        assert resp.status_code == 404
        assert resp.json() == {"detail": {"error": "posting_not_found", "posting_id": posting_id}}


def test_titles_may_repeat(recruiter):
    a = recruiter.post("/postings", json=_job(title="Same title"))
    b = recruiter.post("/postings", json=_job(title="Same title"))
    assert a.status_code == b.status_code == 201
    assert a.json()["posting_id"] != b.json()["posting_id"]


def test_an_office_with_no_country_is_fine(recruiter):
    from jobsboard.auth.admin import upsert_office

    office_id = f"x-{uuid.uuid4().hex[:8]}"
    with transaction() as s:
        upsert_office(s, office_id, "Remote", None, "Example Group Inc.")
    assert recruiter.post("/postings", json=_job(office_id=office_id)).status_code == 201
