"""Read side of the Conductor for the support admin's observability view (backend-design.md §3.4,
E8, INV-16).

Every run in the system, with each agent step's state, attempts and timings, plus a summary and
per-agent statistics. Only reads. Step outputs and input hashes are never selected: outputs can
hold personal data (extracted or redacted resume text), and a hash can point back to it.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from jobsboard.orchestrator.models import JobRow, RunStatus, StepStatus, WorkflowRunRow, WorkflowStepRow
from jobsboard.orchestrator.workflows import WorkflowKind, get_workflow, registered_names

ACTIVE = frozenset({RunStatus.RUNNING.value, RunStatus.PAUSED.value})


def _ts(t: datetime | None) -> str | None:
    return t.isoformat() if t else None


def _ms(start: datetime | None, end: datetime | None) -> int | None:
    if start is None or end is None:
        return None
    return int((end - start).total_seconds() * 1000)


def _filtered(query: Select[Any], workflow: WorkflowKind | None, since: datetime | None) -> Select[Any]:
    if workflow is not None:
        query = query.where(WorkflowRunRow.workflow == workflow.value)
    if since is not None:
        query = query.where(WorkflowRunRow.started_at >= (since if since.tzinfo else since.replace(tzinfo=UTC)))
    return query


def _step_order(workflow: str) -> list[str]:
    """The workflow's steps in order, or [] for a workflow this process has not registered."""
    return [st.name for st in get_workflow(workflow).steps] if workflow in registered_names() else []


def step_state(last_status: str | None, *, run_status: str, is_current: bool) -> str:
    """The state shown for one step of a run (§3.4), from its last attempt's status."""
    if last_status is None:
        return "queued" if is_current and run_status == RunStatus.RUNNING.value else "not_reached"
    if last_status == StepStatus.OK.value:
        return "passed"
    if last_status == StepStatus.RETRY.value:
        return "retrying" if run_status in ACTIVE else "failed"
    return {
        StepStatus.REJECT.value: "rejected",
        StepStatus.NEEDS_REVIEW.value: "needs_review",
        StepStatus.APPROVED.value: "approved",
        StepStatus.REFUSED.value: "refused",
    }.get(last_status, last_status)


def _attempt(st: Any) -> dict[str, Any]:
    return {
        "step": st.step,
        "attempt": st.attempt,
        "status": st.status,
        "error": st.error,
        "started_at": _ts(st.started_at),
        "finished_at": _ts(st.finished_at),
        "duration_ms": _ms(st.started_at, st.finished_at),
    }


def _run(run: WorkflowRunRow, attempts: list[Any]) -> dict[str, Any]:
    by_step: dict[str, list[Any]] = defaultdict(list)
    for st in attempts:
        by_step[st.step].append(st)
    order = _step_order(run.workflow)
    order += [name for name in by_step if name not in order]  # a step since removed from the workflow
    steps = []
    for name in order:
        tries = by_step.get(name, [])
        last = tries[-1] if tries else None
        durations = [d for d in (_ms(t.started_at, t.finished_at) for t in tries) if d is not None]
        steps.append({
            "step": name,
            "state": step_state(last.status if last else None, run_status=run.status,
                                is_current=name == run.current_step),
            "attempts": len(tries),
            "error": last.error if last else None,
            "started_at": _ts(tries[0].started_at) if tries else None,
            "finished_at": _ts(last.finished_at) if last else None,
            "duration_ms": sum(durations) if tries else None,
        })
    return {
        "run_id": run.id,
        "workflow": run.workflow,
        "subject_id": run.subject_id,
        "status": run.status,
        "current_step": run.current_step,
        "reason": run.reason,
        "started_at": _ts(run.started_at),
        "finished_at": _ts(run.finished_at),
        "duration_ms": _ms(run.started_at, run.finished_at),
        "steps": steps,
        "attempts": [_attempt(st) for st in attempts],
    }


# Only these columns of workflow_steps are read (INV-16): never `output` or `input_hash`.
_STEP_COLUMNS = (WorkflowStepRow.id, WorkflowStepRow.run_id, WorkflowStepRow.step, WorkflowStepRow.attempt,
                 WorkflowStepRow.status, WorkflowStepRow.error, WorkflowStepRow.started_at,
                 WorkflowStepRow.finished_at)


def overview(s: Session, *, workflow: WorkflowKind | None = None, status: RunStatus | None = None,
             since: datetime | None = None, limit: int = 50) -> dict[str, Any]:
    """E8's response (backend-design.md §3.4)."""
    counts = dict(s.execute(_filtered(
        select(WorkflowRunRow.status, func.count()).group_by(WorkflowRunRow.status), workflow, since)).all())
    queued = s.execute(_filtered(
        select(func.count(JobRow.id)).join(WorkflowRunRow, WorkflowRunRow.id == JobRow.run_id),
        workflow, since)).scalar_one()

    duration = func.extract("epoch", WorkflowStepRow.finished_at - WorkflowStepRow.started_at) * 1000
    stats = s.execute(_filtered(
        select(WorkflowRunRow.workflow, WorkflowStepRow.step, WorkflowStepRow.status, func.count(),
               func.sum(duration), func.max(duration))
        .join(WorkflowRunRow, WorkflowRunRow.id == WorkflowStepRow.run_id)
        .group_by(WorkflowRunRow.workflow, WorkflowStepRow.step, WorkflowStepRow.status),
        workflow, since)).all()
    agents: dict[tuple[str, str], dict[str, Any]] = {}
    totals: dict[tuple[str, str], float] = defaultdict(float)
    for wf, step, st_status, n, total, longest in stats:
        row = agents.setdefault((wf, step), {
            "workflow": wf, "step": step, "attempts": 0,
            **{k.value: 0 for k in StepStatus}, "avg_ms": None, "max_ms": None})
        row["attempts"] += n
        row[st_status] = row.get(st_status, 0) + n
        totals[(wf, step)] += float(total or 0)
        if longest is not None:
            row["max_ms"] = max(row["max_ms"] or 0, int(longest))
    for key, row in agents.items():
        row["avg_ms"] = int(totals[key] / row["attempts"]) if row["attempts"] else None

    def agent_order(key: tuple[str, str]) -> tuple[str, int, str]:
        order = _step_order(key[0])
        return (key[0], order.index(key[1]) if key[1] in order else len(order), key[1])

    query = _filtered(select(WorkflowRunRow), workflow, since)
    if status is not None:
        query = query.where(WorkflowRunRow.status == status.value)
    runs = s.execute(query.order_by(WorkflowRunRow.seq.desc()).limit(limit)).scalars().all()
    attempts: dict[str, list[Any]] = defaultdict(list)
    if runs:
        for st in s.execute(select(*_STEP_COLUMNS)
                            .where(WorkflowStepRow.run_id.in_([r.id for r in runs]))
                            .order_by(WorkflowStepRow.id)).all():
            attempts[st.run_id].append(st)

    return {
        "summary": {
            "runs_by_status": {k.value: int(counts.get(k.value, 0)) for k in RunStatus},
            "queued_jobs": int(queued),
        },
        "agents": [agents[k] for k in sorted(agents, key=agent_order)],
        "runs": [_run(run, attempts[run.id]) for run in runs],
    }
