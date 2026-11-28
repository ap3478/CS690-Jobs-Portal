"""Tests added from the mutation run (handout 6c). Each one kills a mutant that survived the first
run (evidence/final/mutation-backend-run1.txt); the mutant's id is in the test's docstring.
Expected values come from the design docs (S-1 §4/D4, S-3 §4/D3/D5), not from the code."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from jobsboard.pipeline import ApplicationNotFound, ApplicationStore, InvalidTransition, Stage, move_stage
from jobsboard.ranking import Candidate, DuplicateApplication, InvalidFitScore, InvalidSkill, rank_applicants

T0 = datetime(2026, 11, 16, 9, 0, tzinfo=UTC)


def test_errors_carry_a_readable_message():
    """Kills the four `super().__init__(None)` mutants of InvalidFitScore, DuplicateApplication,
    ApplicationNotFound and InvalidTransition: each error's text names its values (logs, 500 pages)."""
    assert "a1" in str(InvalidFitScore("a1", 101)) and "101" in str(InvalidFitScore("a1", 101))
    assert "a2" in str(DuplicateApplication("a2"))
    assert "a3" in str(ApplicationNotFound("a3"))
    message = str(InvalidTransition(Stage.APPLIED, Stage.INTERVIEW))
    assert "Applied" in message and "Interview" in message


def test_invalid_skill_keeps_the_offending_skill():
    """Kills ranking x__validate__mutmut_2 and _20 (`InvalidSkill(None)`): S-3 D3 says exceptions
    keep their constructor arguments, so the caller can say which skill was blank."""
    with pytest.raises(InvalidSkill) as required:
        rank_applicants(frozenset({"   "}), [])
    assert required.value.skill == "   "
    with pytest.raises(InvalidSkill) as candidate:
        rank_applicants(frozenset(), [Candidate("a", frozenset({" \t"}), 5)])
    assert candidate.value.skill == " \t"


def test_ties_use_applied_at_even_when_the_later_applicant_has_the_smaller_id():
    """Kills ranking x_rank_applicants__mutmut_37 (`applied_at or datetime.min` -> `and`): with equal
    scores the earliest applicant comes first (S-3 D5, A-18), whatever the ids. The existing tie test
    used ids that sort the same way as the times, so it could not tell the two keys apart."""
    ranked = rank_applicants(frozenset(), [
        Candidate("aaa-later", frozenset(), 70, T0 + timedelta(minutes=30)),
        Candidate("zzz-earlier", frozenset(), 70, T0),
    ])
    assert [e.application_id for e in ranked] == ["zzz-earlier", "aaa-later"]


def test_in_memory_store_ids_lookups_and_listing():
    """Kills pipeline ApplicationStore create__mutmut_2 (id None), get__mutmut_1 (error without its id)
    and list_for_posting__mutmut_1 (`==` -> `!=`): S-1 §4/§5 and D4."""
    store = ApplicationStore()
    a = store.create("P", "x")
    b = store.create("Q", "y")
    assert isinstance(a.application_id, str) and len(a.application_id) == 32 and a.application_id != b.application_id
    assert [app.application_id for app in store.list_for_posting("P")] == [a.application_id]
    with pytest.raises(ApplicationNotFound) as exc:
        store.get("missing-id")
    assert exc.value.application_id == "missing-id"
    with pytest.raises(ApplicationNotFound) as exc:
        move_stage(store, "missing-id", Stage.SCREENED)
    assert exc.value.application_id == "missing-id"
