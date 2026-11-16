"""Acceptance test for S-12, a short written explanation of fit (docs/design/S-12.md, AG-7.md).

Written from AC-18 in backlog/backlog.md before any explanation code existed. Not built yet, so the
test is skipped with a reason naming its AC. Do not delete or weaken it; remove the skip only when
S-12 and Narrator (AG-7) are built, with Aditya's approval.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

MAX_WORDS = 60  # S-12 D2


# AC-18: Given an application has a fit score with at least one matched and one missing required
# skill, When the recruiter opens it, Then a written explanation of at most EXPLANATION_MAX_WORDS
# words names at least one matched and one missing required skill.
@pytest.mark.skip(reason="AC-18: S-12 and AG-7 Narrator not built yet")
def test_ac18_explanation_names_matched_and_missing(sign_in, new_application):
    from datetime import UTC, datetime
    from fractions import Fraction

    from jobsboard import settings
    from jobsboard.agents.base import AgentContext
    from jobsboard.agents.explanation import ExplanationAgent, ExplanationInput
    from jobsboard.api import app
    from jobsboard.db.engine import transaction
    from jobsboard.db.scores import save_score
    from jobsboard.scoring import score

    assert settings.EXPLANATION_MAX_WORDS == MAX_WORDS
    _, application_id = new_application()
    result = score(["Java", "kdb+"], ["SQL"], ["Java"], w_req=Fraction("0.7"), w_pref=Fraction("0.3"))
    with transaction() as s:
        save_score(s, application_id, result, w_req=Fraction("0.7"), w_pref=Fraction("0.3"),
                   now=lambda: datetime.now(UTC))
    ExplanationAgent().run(ExplanationInput(
        application_id=application_id, document_id="d" * 32, scored=True,
        matched_required=list(result.matched_required), missing_required=list(result.missing_required),
        matched_preferred=list(result.matched_preferred), missing_preferred=list(result.missing_preferred),
    ), AgentContext())

    shown = sign_in(TestClient(app)).get(f"/applications/{application_id}").json()
    explanation = shown["explanation"]
    assert explanation and len(explanation.split()) <= MAX_WORDS
    assert "Java" in explanation and "kdb+" in explanation
