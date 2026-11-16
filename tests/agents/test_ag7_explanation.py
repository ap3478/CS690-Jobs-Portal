"""Contract tests for AG-7 Narrator (docs/design/AG-7.md §6, §7), written in the design step before any
explanation code existed. Not built yet, so the whole module is skipped with a reason naming AG-7.
Do not delete or weaken these tests; remove the skip only when Narrator is built, with Aditya's
approval."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.skip(reason="AG-7 Narrator not built yet")


def _t(mr, xr, mp, xp, max_words=60):
    from jobsboard.explanation import template

    return template(mr, xr, mp, xp, max_words=max_words)


# --- R2 the template ----------------------------------------------------------------------------


@pytest.mark.parametrize(("lists", "expected"), [
    ((["Java"], ["kdb+"], ["SQL"], []),
     "Matches 1 of 2 required skills: Java; missing kdb+. Matches 1 of 1 preferred skills: SQL."),
    ((["Java", "kdb+"], [], [], ["SQL"]),
     "Matches 2 of 2 required skills: Java, kdb+. Matches 0 of 1 preferred skills; missing SQL."),
    (([], ["Java"], [], []), "Matches 0 of 1 required skills; missing Java."),
    (([], [], [], []), "No required skills."),
    (([], [], ["SQL"], ["Go"]), "No required skills. Matches 1 of 2 preferred skills: SQL; missing Go."),
])
def test_template_text(lists, expected):
    assert _t(*lists) == expected


def test_long_lists_are_shortened_to_fit_keeping_each_first_skill():
    matched = [f"Skill{i}" for i in range(20)]
    missing = [f"Gap{i}" for i in range(20)]
    text = _t(matched, missing, ["Pref0", "Pref1"], [], max_words=25)
    assert len(text.split()) <= 25
    for first in ("Skill0", "Gap0", "Pref0"):
        assert first in text
    assert "more" in text and "Matches 20 of 40 required skills" in text


def test_the_same_lists_give_the_same_text():
    lists = (["Java"], ["kdb+"], ["SQL"], ["Go"])
    assert _t(*lists) == _t(*lists)


# --- the agent (R3, R4) -------------------------------------------------------------------------


def _input(application_id: str, scored: bool = True):
    from jobsboard.agents.explanation import ExplanationInput

    return ExplanationInput(application_id=application_id, document_id="d" * 32, scored=scored,
                            matched_required=["Java"], missing_required=["kdb+"],
                            matched_preferred=["SQL"], missing_preferred=[])


@pytest.fixture
def scored_application(new_application):
    from datetime import UTC, datetime
    from fractions import Fraction

    from jobsboard.db.engine import transaction
    from jobsboard.db.scores import save_score
    from jobsboard.scoring import score

    def _make(llm_allowed: bool = False) -> str:
        from jobsboard.db.models import ApplicationRow

        _, application_id = new_application()
        result = score(["Java", "kdb+"], ["SQL"], ["Java", "SQL"], w_req=Fraction("0.7"), w_pref=Fraction("0.3"))
        with transaction() as s:
            save_score(s, application_id, result, w_req=Fraction("0.7"), w_pref=Fraction("0.3"),
                       now=lambda: datetime.now(UTC))
            s.get(ApplicationRow, application_id).llm_allowed = llm_allowed
        return application_id
    return _make


def _stored(application_id: str) -> tuple[str | None, str | None]:
    from jobsboard.db.engine import transaction
    from jobsboard.db.scores import ScoreRow

    with transaction() as s:
        row = s.get(ScoreRow, application_id)
        return row.explanation, row.explanation_source


def _run(application_id: str, llm=None, scored: bool = True):
    from jobsboard.agents.base import AgentContext
    from jobsboard.agents.explanation import ExplanationAgent

    return ExplanationAgent().run(_input(application_id, scored), AgentContext(llm=llm))


def test_template_is_stored_without_an_llm(scored_application):
    application_id = scored_application()
    result = _run(application_id)
    assert result.status.value == "ok" and result.output.source == "template"
    assert _stored(application_id) == (result.output.text, "template")


def test_llm_is_not_called_when_not_allowed(scored_application):
    from jobsboard.adapters.llm import ScriptedLLM

    llm = ScriptedLLM()
    _run(scored_application(llm_allowed=False), llm=llm)
    assert llm.requests == []


def test_a_good_llm_reply_is_used(scored_application):
    from jobsboard.adapters.llm import ScriptedLLM

    application_id = scored_application(llm_allowed=True)
    reply = "Strong on Java and SQL, but lacks kdb+ experience."
    llm = ScriptedLLM(reply)
    result = _run(application_id, llm=llm)
    assert (result.output.text, result.output.source) == (reply, "llm")
    prompt = llm.requests[0].prompt
    assert "Java" in prompt and "kdb+" in prompt


@pytest.mark.parametrize("reply", [
    "Strong on Java.",  # leaves out the missing required skill
    " ".join(["word"] * 61) + " Java kdb+",  # over the limit
])
def test_a_bad_llm_reply_falls_back_to_the_template(scored_application, reply):
    from jobsboard.adapters.llm import ScriptedLLM

    result = _run(scored_application(llm_allowed=True), llm=ScriptedLLM(reply))
    assert result.output.source == "template"


def test_an_unavailable_llm_falls_back_to_the_template(scored_application):
    from jobsboard.adapters.llm import LLMUnavailable, ScriptedLLM

    result = _run(scored_application(llm_allowed=True), llm=ScriptedLLM(LLMUnavailable("down")))
    assert (result.status.value, result.output.source) == ("ok", "template")


def test_not_scored_writes_nothing(scored_application):
    application_id = scored_application()
    result = _run(application_id, scored=False)
    assert (result.status.value, result.output.text, result.output.source) == ("ok", None, None)
    assert _stored(application_id) == (None, None)


def test_rescoring_clears_the_explanation(scored_application):
    from datetime import UTC, datetime
    from fractions import Fraction

    from jobsboard.db.engine import transaction
    from jobsboard.db.scores import save_score
    from jobsboard.scoring import score

    application_id = scored_application()
    _run(application_id)
    with transaction() as s:
        save_score(s, application_id, score(["Java"], [], ["Java"], w_req=Fraction("0.7"), w_pref=Fraction("0.3")),
                   w_req=Fraction("0.7"), w_pref=Fraction("0.3"), now=lambda: datetime.now(UTC))
    assert _stored(application_id) == (None, None)
