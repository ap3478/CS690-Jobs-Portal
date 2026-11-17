"""Read side of the Conductor for the workflow page (architecture.md §4.4, S-18).

Shows each step attempt's status, attempt number, error and timings. Step outputs are left
out: they can hold personal data (extracted or redacted resume text).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from jobsboard.orchestrator.models import WorkflowRunRow, WorkflowStepRow


def _ts(t: datetime | None) -> str | None:
    return t.isoformat() if t else None


def runs_for_subject(s: Session, subject_id: str) -> list[dict[str, Any]]:
    return runs_for_subjects(s, [subject_id])


def runs_for_subjects(s: Session, subject_ids: list[str]) -> list[dict[str, Any]]:
    """Runs of any of these subjects (an application and its documents, S-8 D5), oldest first."""
    runs = s.execute(
        select(WorkflowRunRow)
        .where(WorkflowRunRow.subject_id.in_(subject_ids))
        .order_by(WorkflowRunRow.seq)
    ).scalars().all()
    return [_run_view(s, run) for run in runs]


def run_view(s: Session, run_id: str) -> dict[str, Any] | None:
    """One run as the workflow page shows it (the review endpoints' response), or None."""
    run = s.get(WorkflowRunRow, run_id)
    return None if run is None else _run_view(s, run)


def _run_view(s: Session, run: WorkflowRunRow) -> dict[str, Any]:
    steps = s.execute(
        select(WorkflowStepRow)
        .where(WorkflowStepRow.run_id == run.id)
        .order_by(WorkflowStepRow.id)
    ).scalars()
    return {
        "run_id": run.id,
        "workflow": run.workflow,
        "status": run.status,
        "current_step": run.current_step,
        "reason": run.reason,
        "started_at": _ts(run.started_at),
        "finished_at": _ts(run.finished_at),
        "steps": [
            {
                "step": st.step,
                "attempt": st.attempt,
                "status": st.status,
                "error": st.error,
                "reviewed_by": st.reviewed_by,
                "started_at": _ts(st.started_at),
                "finished_at": _ts(st.finished_at),
            }
            for st in steps
        ],
    }
