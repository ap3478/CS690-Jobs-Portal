"""The Conductor's runner (architecture.md §4.3 and §6).

A job is handled in three phases so no database transaction stays open while an agent runs:

1. **Claim** (one transaction): lock one due job with `SELECT … FOR UPDATE SKIP LOCKED` and
   mark it `locked_by` this worker until `locked_until`.
2. **Prepare** (one transaction): stop if the run is no longer running or its subject was
   erased (R6); skip the step if it already has an `ok` result (R5); otherwise build the
   agent's input from earlier outputs (D4).
3. **Run and record**: call the agent outside any transaction, then in one transaction check
   the job is still ours and the subject still exists (R6), save the attempt, and move the
   run on: next step (R1), retry with backoff or fail (R2), end (R3) or pause (R4).

The inline runner (`run_inline`, used by tests) and the worker share these functions.
"""
from __future__ import annotations

import hashlib
import uuid
from collections.abc import Callable, Collection
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from pydantic import BaseModel
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from jobsboard import settings
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.db.engine import transaction
from jobsboard.orchestrator.models import (
    TERMINAL,
    JobRow,
    RunStatus,
    StepStatus,
    WorkflowRunRow,
    WorkflowStepRow,
)
from jobsboard.orchestrator.workflows import Workflow, WorkflowError, get_workflow

Clock = Callable[[], datetime]


def utcnow() -> datetime:
    return datetime.now(UTC)


class RunNotFound(WorkflowError):
    def __init__(self, run_id: str) -> None:
        super().__init__(f"workflow run not found: {run_id}")
        self.run_id = run_id


class RunNotPaused(WorkflowError):
    def __init__(self, run_id: str, status: str) -> None:
        super().__init__(f"workflow run {run_id} is {status}, not paused")
        self.run_id = run_id
        self.status = status


@dataclass(frozen=True)
class ClaimedJob:
    job_id: int
    run_id: str
    step: str
    worker_id: str


# --- starting, approving, refusing -------------------------------------------------------


def start(workflow_name: str, subject_id: str, *, now: Clock = utcnow) -> str:
    """Create a run and queue its first step. Returns the run id."""
    with transaction() as s:
        return start_in(s, workflow_name, subject_id, now=now)


def start_in(s: Session, workflow_name: str, subject_id: str, *, now: Clock = utcnow) -> str:
    """`start`, but in the caller's transaction (AG-8 D1): the run exists exactly when the
    caller's other writes commit. Returns the run id."""
    workflow = get_workflow(workflow_name)
    first = workflow.steps[0].name
    t = now()
    run_id = uuid.uuid4().hex
    s.add(
        WorkflowRunRow(
            id=run_id,
            workflow=workflow.name,
            subject_id=subject_id,
            status=RunStatus.RUNNING.value,
            current_step=first,
            started_at=t,
        )
    )
    s.flush()
    s.add(JobRow(run_id=run_id, step=first, run_after=t, attempts=0))
    s.flush()
    return run_id


def approve(run_id: str, reviewer: str, *, now: Clock = utcnow) -> None:
    """R4: a reviewer approves a paused run; it continues with the next step."""
    with transaction() as s:
        run, row = _paused_run_and_step(s, run_id)
        row.status = StepStatus.APPROVED.value
        row.reviewed_by = reviewer
        run.status = RunStatus.RUNNING.value
        _advance(s, run, get_workflow(run.workflow), row.step, now())


def refuse(run_id: str, reviewer: str, *, now: Clock = utcnow) -> None:
    """R4: a reviewer refuses a paused run; it ends."""
    with transaction() as s:
        run, row = _paused_run_and_step(s, run_id)
        row.status = StepStatus.REFUSED.value
        row.reviewed_by = reviewer
        _finish(s, run, RunStatus.REJECTED, now(), f"{row.step}: refused by reviewer")


def cancel_runs_for_subject(subject_id: str, *, now: Clock = utcnow) -> int:
    """R6 for runs with no queued job (paused at review): mark every unfinished run of this
    subject `cancelled`. Sweeper (AG-9 R3) calls this before it deletes the subject's data.
    Returns the number of runs cancelled."""
    with transaction() as s:
        runs = s.execute(
            select(WorkflowRunRow)
            .where(
                WorkflowRunRow.subject_id == subject_id,
                WorkflowRunRow.status.in_([RunStatus.RUNNING.value, RunStatus.PAUSED.value]),
            )
            .with_for_update()
        ).scalars().all()
        t = now()
        for run in runs:
            _finish(s, run, RunStatus.CANCELLED, t, "subject erased")
        return len(runs)


def _paused_run_and_step(s: Session, run_id: str) -> tuple[WorkflowRunRow, WorkflowStepRow]:
    run = s.get(WorkflowRunRow, run_id, with_for_update=True)
    if run is None:
        raise RunNotFound(run_id)
    if run.status != RunStatus.PAUSED.value:
        raise RunNotPaused(run_id, run.status)
    row = s.execute(
        select(WorkflowStepRow)
        .where(
            WorkflowStepRow.run_id == run_id,
            WorkflowStepRow.step == run.current_step,
            WorkflowStepRow.status == StepStatus.NEEDS_REVIEW.value,
        )
        .order_by(WorkflowStepRow.attempt.desc())
        .limit(1)
    ).scalar_one()
    return run, row


# --- claiming and executing jobs ---------------------------------------------------------


def claim_job(
    worker_id: str,
    *,
    run_id: str | None = None,
    workflows: Collection[str] | None = None,
    ignore_schedule: bool = False,
    now: Clock = utcnow,
) -> ClaimedJob | None:
    """Phase 1: lock one due, unlocked (or expired-lock) job for this worker."""
    t = now()
    query = select(JobRow).where(or_(JobRow.locked_until.is_(None), JobRow.locked_until < t))
    if not ignore_schedule:
        query = query.where(JobRow.run_after <= t)
    if run_id is not None:
        query = query.where(JobRow.run_id == run_id)
    if workflows is not None:
        query = query.join(WorkflowRunRow, WorkflowRunRow.id == JobRow.run_id).where(
            WorkflowRunRow.workflow.in_(list(workflows))
        )
    query = (
        query.order_by(JobRow.run_after, JobRow.id)
        .limit(1)
        .with_for_update(skip_locked=True, of=JobRow)
    )
    with transaction() as s:
        job = s.execute(query).scalar_one_or_none()
        if job is None:
            return None
        job.locked_by = worker_id
        job.locked_until = t + timedelta(seconds=settings.JOB_LOCK_SECONDS)
        return ClaimedJob(job_id=job.id, run_id=job.run_id, step=job.step, worker_id=worker_id)


def execute_job(
    claimed: ClaimedJob, *, ctx: AgentContext | None = None, now: Clock = utcnow
) -> None:
    """Phases 2 and 3 for one claimed job."""
    prepared = _prepare(claimed, now)
    if prepared is None:
        return
    workflow, agent_input = prepared
    step = workflow.step(claimed.step)

    started = now()
    try:
        result = step.agent.run(agent_input, ctx or AgentContext())
        if not isinstance(result, AgentResult):
            raise TypeError(f"agent {step.agent.name} returned {type(result).__name__}")
    except Exception as exc:  # noqa: BLE001 - any agent failure is a failed attempt (R2)
        result = AgentResult[Any](status=AgentStatus.RETRY, reason=_describe(exc))
    finished = now()

    _record(claimed, workflow, agent_input, result, started, finished)


def run_inline(
    run_id: str, *, ctx: AgentContext | None = None, now: Clock = utcnow, max_jobs: int = 1000
) -> str:
    """Run a workflow synchronously until it finishes or pauses (tests; architecture D1).

    Retry waits are recorded in `jobs.run_after` but not slept through. Returns the status.
    """
    for _ in range(max_jobs):
        claimed = claim_job("inline", run_id=run_id, ignore_schedule=True, now=now)
        if claimed is None:
            break
        execute_job(claimed, ctx=ctx, now=now)
    with transaction() as s:
        run = s.get(WorkflowRunRow, run_id)
        if run is None:
            raise RunNotFound(run_id)
        return run.status


def _prepare(claimed: ClaimedJob, now: Clock) -> tuple[Workflow, BaseModel] | None:
    """Phase 2. Returns None when there is nothing to run."""
    with transaction() as s:
        job = _own_job(s, claimed)
        if job is None:
            return None
        run = s.get(WorkflowRunRow, claimed.run_id, with_for_update=True)
        if run is None or run.status != RunStatus.RUNNING.value:
            s.delete(job)
            return None
        workflow = get_workflow(run.workflow)
        if not workflow.subject_exists(s, run.subject_id):  # R6
            _finish(s, run, RunStatus.CANCELLED, now(), "subject erased")
            return None
        if _has_ok_result(s, run.id, claimed.step):  # R5
            _advance(s, run, workflow, claimed.step, now())
            return None
        outputs = _outputs(s, run.id)
        agent_input = workflow.step(claimed.step).build_input(run.subject_id, outputs)
        return workflow, agent_input


def _record(
    claimed: ClaimedJob,
    workflow: Workflow,
    agent_input: BaseModel,
    result: AgentResult[Any],
    started: datetime,
    finished: datetime,
) -> None:
    """Phase 3."""
    with transaction() as s:
        job = _own_job(s, claimed)
        if job is None:  # the run was cancelled or another worker took over
            return
        run = s.get(WorkflowRunRow, claimed.run_id, with_for_update=True)
        if run is None or run.status != RunStatus.RUNNING.value:
            s.delete(job)
            return
        if not workflow.subject_exists(s, run.subject_id):  # R6: erased while the step ran
            _finish(s, run, RunStatus.CANCELLED, finished, "subject erased")
            return

        attempt = job.attempts + 1
        s.add(
            WorkflowStepRow(
                run_id=run.id,
                step=claimed.step,
                attempt=attempt,
                status=result.status.value,
                input_hash=_hash(agent_input),
                output=result.output.model_dump(mode="json") if result.output else None,
                error=None if result.status is AgentStatus.OK else result.reason,
                started_at=started,
                finished_at=finished,
            )
        )

        if result.status is AgentStatus.OK:  # R1
            _advance(s, run, workflow, claimed.step, finished)
        elif result.status is AgentStatus.RETRY:  # R2
            if attempt >= settings.STEP_MAX_ATTEMPTS:
                _finish(s, run, RunStatus.FAILED, finished, f"{claimed.step}: {result.reason}")
            else:
                wait = settings.STEP_BACKOFF_SECONDS[
                    min(attempt - 1, len(settings.STEP_BACKOFF_SECONDS) - 1)
                ]
                job.attempts = attempt
                job.run_after = finished + timedelta(seconds=wait)
                job.locked_by = None
                job.locked_until = None
        elif result.status is AgentStatus.REJECT:  # R3
            _finish(s, run, RunStatus.REJECTED, finished, f"{claimed.step}: {result.reason}")
        else:  # NEEDS_REVIEW, R4
            run.status = RunStatus.PAUSED.value
            run.reason = f"{claimed.step}: {result.reason}" if result.reason else None
            s.delete(job)


# --- helpers -----------------------------------------------------------------------------


def _own_job(s: Session, claimed: ClaimedJob) -> JobRow | None:
    job = s.get(JobRow, claimed.job_id, with_for_update=True)
    if job is None or job.locked_by != claimed.worker_id or job.step != claimed.step:
        return None
    return job


def _advance(s: Session, run: WorkflowRunRow, workflow: Workflow, done_step: str, t: datetime) -> None:
    nxt = workflow.next_step(done_step)
    if nxt is None:
        _finish(s, run, RunStatus.DONE, t, None)
        return
    run.current_step = nxt
    run.reason = None
    job = s.execute(select(JobRow).where(JobRow.run_id == run.id)).scalar_one_or_none()
    if job is None:
        s.add(JobRow(run_id=run.id, step=nxt, run_after=t, attempts=0))
    else:
        job.step = nxt
        job.attempts = 0
        job.run_after = t
        job.locked_by = None
        job.locked_until = None


def _finish(
    s: Session, run: WorkflowRunRow, status: RunStatus, t: datetime, reason: str | None
) -> None:
    assert status in TERMINAL
    run.status = status.value
    run.reason = reason
    run.finished_at = t
    job = s.execute(select(JobRow).where(JobRow.run_id == run.id)).scalar_one_or_none()
    if job is not None:
        s.delete(job)


def _has_ok_result(s: Session, run_id: str, step: str) -> bool:
    return (
        s.execute(
            select(WorkflowStepRow.id).where(
                WorkflowStepRow.run_id == run_id,
                WorkflowStepRow.step == step,
                WorkflowStepRow.status.in_([StepStatus.OK.value, StepStatus.APPROVED.value]),
            )
        ).first()
        is not None
    )


def _outputs(s: Session, run_id: str) -> dict[str, dict[str, Any]]:
    """Latest accepted output of each earlier step (D4)."""
    rows = s.execute(
        select(WorkflowStepRow)
        .where(
            WorkflowStepRow.run_id == run_id,
            WorkflowStepRow.status.in_([StepStatus.OK.value, StepStatus.APPROVED.value]),
        )
        .order_by(WorkflowStepRow.attempt)
    ).scalars()
    return {r.step: (r.output or {}) for r in rows}


def _hash(model: BaseModel) -> str:
    return hashlib.sha256(model.model_dump_json().encode("utf-8")).hexdigest()


def _describe(exc: Exception) -> str:
    # The exception type and message only: agents must keep personal data out of messages.
    return f"{type(exc).__name__}: {exc}"[:500]
