"""S-11 compare shortlisted candidates (docs/design/S-11.md §4, §6). Reads only; writes nothing."""
from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from jobsboard.auth.models import Role, UserRow
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import PostingRow, get_posting
from jobsboard.db.scores import ScoreRow
from jobsboard.pipeline import Stage
from jobsboard.postings import PostingNotFound
from jobsboard.ranking import Candidate, rank_applicants

log = logging.getLogger(__name__)
SHORTLIST = (Stage.INTERVIEW.value, Stage.OFFER.value)  # D3


def comparison(s: Session, posting_id: str, *, viewer_id: str, viewer_role: Role) -> dict[str, Any]:
    """R1 to R6. A hiring manager who is not the posting's assigned manager gets PostingNotFound,
    the same as a posting that does not exist (§4)."""
    posting_row = s.get(PostingRow, posting_id)
    if posting_row is None or (viewer_role is Role.HIRING_MANAGER and posting_row.hiring_manager_id != viewer_id):
        raise PostingNotFound(posting_id)
    posting = get_posting(s, posting_id)

    rows = s.execute(
        select(ApplicationRow, UserRow, ScoreRow)
        .join(UserRow, UserRow.id == ApplicationRow.applicant_id)
        .outerjoin(ScoreRow, ScoreRow.application_id == ApplicationRow.application_id)
        .where(ApplicationRow.posting_id == posting_id, ApplicationRow.stage.in_(SHORTLIST),
               ApplicationRow.erasure_requested_at.is_(None))  # R1
    ).all()
    if viewer_role is Role.HIRING_MANAGER:  # R2: never the manager's own direct reports
        shown = [r for r in rows if r[1].manager_id != viewer_id]
    else:
        shown = list(rows)
    hidden = len(rows) - len(shown)

    by_id = {a.application_id: (a, u, sc) for a, u, sc in shown}
    scored = [Candidate(application_id=a.application_id,
                        skills=frozenset(sc.matched_required) | frozenset(sc.matched_preferred),
                        fit_score=sc.fit_score, applied_at=a.applied_at)
              for a, _, sc in shown if sc is not None]
    candidates = []
    for entry in rank_applicants(frozenset(posting["required_skills"]), scored):  # R5
        a, u, sc = by_id[entry.application_id]
        candidates.append({
            "application_id": a.application_id, "display_name": u.display_name, "stage": a.stage,
            "fit_score": sc.fit_score, "meets_minimum": entry.meets_minimum, "flag": entry.flag,
            "matched_required": list(sc.matched_required), "missing_required": list(sc.missing_required),
            "matched_preferred": list(sc.matched_preferred), "missing_preferred": list(sc.missing_preferred),
            "explanation": sc.explanation,  # S-12 D3
        })
    for a, u, _ in sorted(((a, u, sc) for a, u, sc in shown if sc is None),
                          key=lambda r: (r[0].applied_at, r[0].application_id)):
        candidates.append({
            "application_id": a.application_id, "display_name": u.display_name, "stage": a.stage,
            "fit_score": None, "meets_minimum": None, "flag": None, "matched_required": [],
            "missing_required": [], "matched_preferred": [], "missing_preferred": [], "explanation": None,
        })

    log.info("comparison viewed: posting %s by %s, %d shown, %d hidden",
             posting_id, viewer_role.value, len(candidates), hidden)  # R6
    return {"posting_id": posting_id, "title": posting["title"], "required_skills": posting["required_skills"],
            "preferred_skills": posting["preferred_skills"], "hidden_count": hidden, "candidates": candidates}
