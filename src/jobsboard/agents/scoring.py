"""AG-6 Gauge (scoring): score the application from Scout's skills with S-4's rules and store it
(docs/design/AG-6.md §6). Never changes the stage (architecture.md R7)."""
from __future__ import annotations

import logging
from datetime import UTC, datetime

from pydantic import BaseModel
from sqlalchemy import select

from jobsboard import settings
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.agents.skill_extraction import is_current
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import get_posting
from jobsboard.db.scores import save_score
from jobsboard.postings import PostingNotFound
from jobsboard.scoring import SCORER_VERSION, score

log = logging.getLogger(__name__)


class ScoringInput(BaseModel):
    document_id: str
    application_id: str
    current: bool
    skills: list[str]


class ScoreResult(BaseModel):
    application_id: str
    scored: bool
    fit_score: int | None = None
    matched_required: list[str] = []
    missing_required: list[str] = []
    matched_preferred: list[str] = []
    missing_preferred: list[str] = []
    meets_minimum: bool | None = None
    scorer_version: str | None = None


class ScoringAgent:
    name = "scoring"

    def run(self, input: ScoringInput, ctx: AgentContext) -> AgentResult[ScoreResult]:
        def not_scored() -> AgentResult[ScoreResult]:  # R5
            log.info("scoring for application %s, document %s: not current", input.application_id, input.document_id)
            return AgentResult[ScoreResult](status=AgentStatus.OK,
                                            output=ScoreResult(application_id=input.application_id, scored=False))

        if not input.current:
            return not_scored()
        with transaction() as s:
            application = s.execute(select(ApplicationRow).where(
                ApplicationRow.application_id == input.application_id).with_for_update()).scalar_one_or_none()
            if application is None:  # R6: erased meanwhile; the Conductor cancels
                return AgentResult[ScoreResult](status=AgentStatus.RETRY, reason="subject missing")
            try:
                posting = get_posting(s, application.posting_id)
            except PostingNotFound:
                return AgentResult[ScoreResult](status=AgentStatus.RETRY, reason="subject missing")
            if not is_current(s, input.application_id, input.document_id):  # R5, checked under the lock
                return not_scored()
            w_req, w_pref = settings.W_REQ, settings.W_PREF  # R1: read at run time
            result = score(posting["required_skills"], posting["preferred_skills"], input.skills,
                           w_req=w_req, w_pref=w_pref)
            save_score(s, input.application_id, result, w_req=w_req, w_pref=w_pref,
                       now=lambda: datetime.now(UTC))  # R2, R3

        log.info("scoring for application %s, document %s: fit_score=%d meets_minimum=%s",
                 input.application_id, input.document_id, result.fit_score, result.meets_minimum)
        return AgentResult[ScoreResult](status=AgentStatus.OK, output=ScoreResult(
            application_id=input.application_id, scored=True, fit_score=result.fit_score,
            matched_required=list(result.matched_required), missing_required=list(result.missing_required),
            matched_preferred=list(result.matched_preferred), missing_preferred=list(result.missing_preferred),
            meets_minimum=result.meets_minimum, scorer_version=SCORER_VERSION))
