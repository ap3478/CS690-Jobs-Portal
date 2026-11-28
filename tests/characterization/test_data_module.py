"""Characterization tests (handout 5a): what the page's data functions do TODAY, right or wrong.

The portal (src/jobsboard/web/routes.py) reads and saves S-1 and S-3 data through these
functions, in process:
- `SqlApplicationStore` (create, get, list_for_posting, save) in src/jobsboard/db/stores.py;
- the API endpoint functions `api.pipeline`, `api.ranked` and `api.change_stage`, which the
  posting page and the Move form call directly;
- `pipeline.allowed_next` / `move_stage` and `ranking.rank_applicants`;
- the page helper `routes._options`, which builds the Move drop-down.

Each function gets a normal case, an empty case and a bad-input case. The expected values were
recorded by running the code at commit a98869f, not derived from the design docs: a surprise here
is a finding for FINAL.md, not something to fix in this step. Findings are marked FINDING.
"""
from __future__ import annotations

import uuid
from datetime import UTC, datetime
from fractions import Fraction

import pytest
from sqlalchemy.exc import IntegrityError

from jobsboard import api
from jobsboard.auth.admin import add_user, get_user_by_email
from jobsboard.auth.models import Role
from jobsboard.auth.web import SignedInUser
from jobsboard.db.engine import transaction
from jobsboard.db.postings import create_posting
from jobsboard.db.scores import save_score
from jobsboard.db.stores import SqlApplicationStore
from jobsboard.pipeline import (
    ApplicationNotFound,
    ApplicationStore,
    InvalidTransition,
    Stage,
    allowed_next,
    move_stage,
)
from jobsboard.postings import PostingNotFound, make_draft
from jobsboard.ranking import Candidate, DuplicateApplication, InvalidFitScore, InvalidSkill, rank_applicants
from jobsboard.scoring import Score
from jobsboard.web.routes import _options

RECRUITER = "recruiter.us@example.com"
SIX = ["Applied", "Screened", "Interview", "Offer", "Rejected", "Withdrawn"]


def _user(email: str = RECRUITER) -> SignedInUser:
    with transaction() as s:
        return SignedInUser.from_row(get_user_by_email(s, email))


def _posting(required: list[str] | None = None) -> str:
    with transaction() as s:
        recruiter = get_user_by_email(s, RECRUITER)
        draft = make_draft(f"Char {uuid.uuid4().hex[:6]}", "x", "Mid", "New York", "us-nyc", required or [], [])
        return create_posting(s, draft, recruiter.id, now=lambda: datetime.now(UTC))["posting_id"]


def _applicant() -> str:
    from conftest import TEST_PASSWORD

    with transaction() as s:
        email = f"char-{uuid.uuid4().hex[:8]}@example.com"
        add_user(s, email, "Char Person", Role.APPLICANT, "us-nyc", TEST_PASSWORD)
        return get_user_by_email(s, email).id


def _application(posting_id: str) -> str:
    with transaction() as s:
        return SqlApplicationStore(s).create(posting_id, _applicant()).application_id


# --- SqlApplicationStore ------------------------------------------------------------------------


def test_store_create_normal_starts_at_applied_with_a_32_char_hex_id():
    posting_id = _posting()
    applicant_id = _applicant()
    with transaction() as s:
        app = SqlApplicationStore(s).create(posting_id, applicant_id)
    assert (app.posting_id, app.applicant_id, app.stage) == (posting_id, applicant_id, Stage.APPLIED)
    assert len(app.application_id) == 32 and int(app.application_id, 16) >= 0


def test_store_create_bad_unknown_posting_raises_integrity_error():
    # Records today's behaviour: no domain error, the foreign key refuses it at flush.
    with pytest.raises(IntegrityError), transaction() as s:
        SqlApplicationStore(s).create("no-such-posting", _applicant())


def test_store_create_bad_same_applicant_twice_raises_integrity_error():
    # INV-6 holds in the database; the store itself does not check (apply() does, first).
    posting_id, applicant_id = _posting(), _applicant()
    with transaction() as s:
        SqlApplicationStore(s).create(posting_id, applicant_id)
    with pytest.raises(IntegrityError), transaction() as s:
        SqlApplicationStore(s).create(posting_id, applicant_id)


def test_store_get_normal_and_bad_unknown_id():
    app_id = _application(_posting())
    with transaction() as s:
        store = SqlApplicationStore(s)
        assert store.get(app_id).stage is Stage.APPLIED
        with pytest.raises(ApplicationNotFound) as exc:
            store.get("does-not-exist")
    assert exc.value.application_id == "does-not-exist"


def test_store_get_empty_id_raises_not_found():
    with transaction() as s, pytest.raises(ApplicationNotFound):
        SqlApplicationStore(s).get("")


def test_store_list_for_posting_normal_keeps_creation_order():
    posting_id = _posting()
    ids = [_application(posting_id) for _ in range(3)]
    with transaction() as s:
        listed = SqlApplicationStore(s).list_for_posting(posting_id)
    assert [a.application_id for a in listed] == ids


def test_store_list_for_posting_empty_and_unknown_give_empty_lists():
    with transaction() as s:
        store = SqlApplicationStore(s)
        assert store.list_for_posting(_posting()) == []
        assert store.list_for_posting("no-such-posting") == []
        assert store.list_for_posting("") == []


def test_store_save_normal_changes_the_stage_without_any_rule_check():
    # FINDING (recorded, not fixed): save() writes any stage it is given, so Applied -> Offer
    # passes here. INV-3 is enforced only because every caller goes through move_stage (ADR 0002).
    posting_id = _posting()
    app_id = _application(posting_id)
    with transaction() as s:
        store = SqlApplicationStore(s)
        app = store.get(app_id)
        from dataclasses import replace

        store.save(replace(app, stage=Stage.OFFER))
    with transaction() as s:
        assert SqlApplicationStore(s).get(app_id).stage is Stage.OFFER


def test_store_save_bad_unknown_application_raises_not_found():
    from jobsboard.pipeline import Application

    with transaction() as s, pytest.raises(ApplicationNotFound):
        SqlApplicationStore(s).save(Application("nope", "p", "a", Stage.SCREENED))


# --- api.pipeline (the posting page's stage lists) ----------------------------------------------


def test_api_pipeline_normal_lists_each_application_under_its_stage():
    posting_id = _posting()
    a, b = _application(posting_id), _application(posting_id)
    with transaction() as s:
        move_stage(SqlApplicationStore(s), b, Stage.REJECTED)
    with transaction() as s:
        result = api.pipeline(posting_id, SqlApplicationStore(s), _user())
    assert result["posting_id"] == posting_id
    assert list(result["stages"]) == SIX
    assert result["stages"]["Applied"] == [a] and result["stages"]["Rejected"] == [b]


def test_api_pipeline_empty_posting_has_all_six_keys_empty():
    posting_id = _posting()
    with transaction() as s:
        assert api.pipeline(posting_id, SqlApplicationStore(s), _user()) == {
            "posting_id": posting_id, "stages": {k: [] for k in SIX}}


def test_api_pipeline_bad_unknown_posting_is_not_an_error():
    # Records today's behaviour: an unknown posting gives 200-style empty lists, not 404.
    with transaction() as s:
        result = api.pipeline("no-such-posting", SqlApplicationStore(s), _user())
    assert result == {"posting_id": "no-such-posting", "stages": {k: [] for k in SIX}}


def test_api_pipeline_does_not_check_the_role_itself():
    # FINDING (recorded): called in process, the function trusts its caller for the role check;
    # FastAPI's Recruiter dependency (and routes.need) do it. An applicant user is accepted here.
    with transaction() as s:
        result = api.pipeline(_posting(), SqlApplicationStore(s), _user("applicant.us@example.com"))
    assert list(result["stages"]) == SIX


# --- api.ranked (the posting page's ranked list) ------------------------------------------------


def _score(app_id: str, fit: int, matched: list[str], missing: list[str]) -> None:
    with transaction() as s:
        save_score(s, app_id, Score(fit, tuple(matched), tuple(missing), (), (), not missing),
                   w_req=Fraction("0.7"), w_pref=Fraction("0.3"), now=lambda: datetime.now(UTC))


def test_api_ranked_normal_qualified_first_then_flagged_then_unscored():
    posting_id = _posting(["Java", "kdb+"])
    flagged, qualified, unscored = (_application(posting_id) for _ in range(3))
    _score(flagged, 90, ["Java"], ["kdb+"])
    _score(qualified, 40, ["Java", "kdb+"], [])
    result = api.ranked(posting_id, _user())
    # FINDING (recorded): in process, a scored entry's missing_required is a tuple (from asdict)
    # while an unscored entry's is a list; over HTTP both are JSON lists, so only in-process
    # callers (the page) can see the difference. The template only iterates over it.
    assert [e["application_id"] for e in result] == [qualified, flagged, unscored]
    assert result[0] == {"application_id": qualified, "fit_score": 40, "meets_minimum": True, "flag": None,
                         "missing_required": ()}
    assert result[1]["flag"] == "Does not meet minimum" and result[1]["missing_required"] == ("kdb+",)
    assert result[2] == {"application_id": unscored, "fit_score": None, "meets_minimum": None, "flag": None,
                         "missing_required": []}


def test_api_ranked_empty_posting_gives_empty_list():
    assert api.ranked(_posting(["Java"]), _user()) == []


def test_api_ranked_bad_unknown_posting_raises_posting_not_found():
    with pytest.raises(PostingNotFound) as exc:
        api.ranked("no-such-posting", _user())
    assert exc.value.posting_id == "no-such-posting"


def test_api_ranked_leaves_out_rejected_and_withdrawn():
    posting_id = _posting()
    kept, rejected, withdrawn = (_application(posting_id) for _ in range(3))
    with transaction() as s:
        move_stage(SqlApplicationStore(s), rejected, Stage.REJECTED)
        move_stage(SqlApplicationStore(s), withdrawn, Stage.WITHDRAWN)
    assert [e["application_id"] for e in api.ranked(posting_id, _user())] == [kept]


# --- api.change_stage (the Move form) -----------------------------------------------------------


def test_api_change_stage_normal_returns_the_moved_application():
    posting_id = _posting()
    app_id = _application(posting_id)
    with transaction() as s:
        result = api.change_stage(app_id, api.MoveStageBody(to_stage=Stage.SCREENED), SqlApplicationStore(s), _user())
    assert result["application_id"] == app_id and result["stage"] == "Screened"
    assert set(result) == {"application_id", "posting_id", "applicant_id", "stage"}


def test_api_change_stage_bad_skip_raises_invalid_transition():
    app_id = _application(_posting())
    with pytest.raises(InvalidTransition) as exc, transaction() as s:
        api.change_stage(app_id, api.MoveStageBody(to_stage=Stage.INTERVIEW), SqlApplicationStore(s), _user())
    assert (exc.value.from_stage, exc.value.to_stage) == (Stage.APPLIED, Stage.INTERVIEW)


def test_api_change_stage_bad_unknown_and_empty_id_raise_not_found():
    for bad in ("no-such-application", ""):
        with pytest.raises(ApplicationNotFound), transaction() as s:
            api.change_stage(bad, api.MoveStageBody(to_stage=Stage.SCREENED), SqlApplicationStore(s), _user())


def test_move_stage_body_bad_names_are_refused_by_the_model():
    from pydantic import ValidationError

    for bad in ("screened", "Hired", "", None, 3):
        with pytest.raises(ValidationError):
            api.MoveStageBody(to_stage=bad)


# --- pipeline.allowed_next, move_stage (in-memory store) ----------------------------------------


@pytest.mark.parametrize(("stage", "expected"), [
    ("Applied", ["Screened", "Rejected", "Withdrawn"]),
    ("Screened", ["Interview", "Rejected", "Withdrawn"]),
    ("Interview", ["Offer", "Rejected", "Withdrawn"]),
    ("Offer", ["Withdrawn"]),
    ("Rejected", []),
    ("Withdrawn", []),
])
def test_allowed_next_and_the_page_options_for_every_stage(stage, expected):
    assert sorted(s.value for s in allowed_next(Stage(stage))) == sorted(expected)
    assert _options(stage) == [s for s in SIX if s in expected]  # drop-down order is Stage order


def test_page_options_bad_stage_name_raises_value_error():
    with pytest.raises(ValueError):
        _options("Hired")


def test_in_memory_move_stage_normal_empty_and_bad():
    store = ApplicationStore()
    assert store.list_for_posting("p") == []
    app = store.create("p", "a")
    assert move_stage(store, app.application_id, Stage.SCREENED).stage is Stage.SCREENED
    with pytest.raises(ApplicationNotFound):
        move_stage(store, "missing", Stage.SCREENED)
    with pytest.raises(InvalidTransition):
        move_stage(store, app.application_id, Stage.SCREENED)  # same-stage move


def test_in_memory_store_accepts_blank_ids():
    # FINDING (recorded): S-1 §5 says posting_id and applicant_id are non-empty, but the
    # in-memory store does not check; only the API's request handling and the database do.
    app = ApplicationStore().create("", "")
    assert (app.posting_id, app.applicant_id, app.stage) == ("", "", Stage.APPLIED)


# --- ranking.rank_applicants --------------------------------------------------------------------


def test_rank_applicants_normal_empty_and_bad():
    ranked = rank_applicants(frozenset({"Java"}), [Candidate("a", frozenset({"Java"}), 10),
                                                    Candidate("b", frozenset(), 99)])
    assert [(e.application_id, e.flag) for e in ranked] == [("a", None), ("b", "Does not meet minimum")]
    assert rank_applicants(frozenset(), []) == []
    with pytest.raises(InvalidFitScore):
        rank_applicants(frozenset(), [Candidate("a", frozenset(), 101)])
    with pytest.raises(DuplicateApplication):
        rank_applicants(frozenset(), [Candidate("a", frozenset(), 1), Candidate("a", frozenset(), 2)])
    with pytest.raises(InvalidSkill):
        rank_applicants(frozenset({" "}), [])
