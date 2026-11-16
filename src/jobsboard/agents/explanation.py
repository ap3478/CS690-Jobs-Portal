"""AG-7 Narrator (explanation): a short written explanation of an application's fit, from its
stored score's skill lists (docs/design/AG-7.md §6). Never changes a score or a stage. Logs never
hold the text, the prompt or the reply (R6)."""
from __future__ import annotations

import logging
from typing import Literal

from pydantic import BaseModel
from sqlalchemy import select

from jobsboard import settings
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.scores import ScoreRow
from jobsboard.explanation import SYSTEM_PROMPT, check_reply, prompt, template

log = logging.getLogger(__name__)


class ExplanationInput(BaseModel):
    application_id: str
    document_id: str
    scored: bool
    matched_required: list[str]
    missing_required: list[str]
    matched_preferred: list[str]
    missing_preferred: list[str]


class Explanation(BaseModel):
    application_id: str
    text: str | None
    source: Literal["template", "llm"] | None


class ExplanationAgent:
    name = "explanation"

    def run(self, input: ExplanationInput, ctx: AgentContext) -> AgentResult[Explanation]:
        def done(text: str | None, source: str | None) -> AgentResult[Explanation]:
            return AgentResult[Explanation](status=AgentStatus.OK, output=Explanation(
                application_id=input.application_id, text=text, source=source))

        if not input.scored:  # R4
            log.info("explanation for application %s: not scored", input.application_id)
            return done(None, None)
        lists = (input.matched_required, input.missing_required, input.matched_preferred, input.missing_preferred)
        max_words = settings.EXPLANATION_MAX_WORDS

        with transaction() as s:  # R5: still the current score? already explained?
            row = s.execute(select(ScoreRow).where(
                ScoreRow.application_id == input.application_id)).scalar_one_or_none()
            if row is None or _lists(row) != lists:
                log.info("explanation for application %s: score changed or gone, nothing written", input.application_id)
                return done(None, None)
            if row.explanation is not None:
                return done(row.explanation, row.explanation_source)
            application = s.get(ApplicationRow, input.application_id)
            llm_allowed = bool(application is not None and application.llm_allowed)

        text, source = template(*lists, max_words=max_words), "template"
        if llm_allowed and ctx.llm is not None:  # R3: one call, never retry or reject for it
            try:
                reply = ctx.llm.complete(SYSTEM_PROMPT, prompt(*lists, max_words=max_words)).text
                reason = check_reply(reply, input.matched_required, input.missing_required, max_words=max_words)
            except Exception:  # noqa: BLE001 - LLMUnavailable or any failure: the template stands
                reason = "unavailable"
            if reason is None:
                text, source = reply.strip(), "llm"
            else:
                log.info("explanation for application %s: llm reply refused (%s)", input.application_id, reason)

        with transaction() as s:
            row = s.execute(select(ScoreRow).where(ScoreRow.application_id == input.application_id)
                            .with_for_update()).scalar_one_or_none()
            if row is None or _lists(row) != lists:  # re-scored while the LLM was answering
                return done(None, None)
            if row.explanation is None:
                row.explanation, row.explanation_source = text, source
            text, source = row.explanation, row.explanation_source
        log.info("explanation for application %s: %s, %d words", input.application_id, source, len(text.split()))
        return done(text, source)


def _lists(row: ScoreRow) -> tuple[list[str], list[str], list[str], list[str]]:
    return (list(row.matched_required), list(row.missing_required), list(row.matched_preferred),
            list(row.missing_preferred))
