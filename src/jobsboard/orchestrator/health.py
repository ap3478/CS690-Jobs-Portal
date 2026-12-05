"""Agent health for the support admin pane (backend-design.md §3.4, E9, INV-17).

Each agent step of every registered workflow is `healthy`, `degraded`, `down` or `idle`, judged
from its recent attempts, its queue, and the services it depends on. Only reads: the one outside
call is the ClamAV PING the caller passes in. Step outputs and input hashes are never selected.
"""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any, Protocol

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from jobsboard.orchestrator.models import JobRow, StepStatus, WorkflowRunRow, WorkflowStepRow
from jobsboard.orchestrator.workflows import get_workflow, registered_names
from jobsboard.settings import HealthSettings

# Which services each agent step needs (§3.4). Every step also needs the database and the worker.
DEPENDS_ON: dict[str, tuple[str, ...]] = {
    "intake": ("storage",),
    "security_scan": ("scanner", "storage"),
    "extraction": ("storage",),
}
_RANK = {"healthy": 0, "idle": 0, "up": 0, "not_configured": 0, "degraded": 1, "down": 2}
_OVERALL = {0: "healthy", 1: "degraded", 2: "down"}
_SUCCESS = (StepStatus.OK.value, StepStatus.APPROVED.value)


class StorageUsage(Protocol):
    max_bytes: int

    def used_bytes(self) -> int: ...


def _minutes(seconds: float) -> str:
    m = int(seconds // 60)
    return f"{m} min" if m < 120 else f"{m // 60} h"


# --- dependencies ---------------------------------------------------------------------------


def _database(s: Session) -> dict[str, str]:
    try:
        s.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001  (any failure means the database is down)
        return {"name": "database", "status": "down", "detail": type(exc).__name__}
    return {"name": "database", "status": "up", "detail": "Answering queries"}


def _scanner(ping: Callable[[], None]) -> dict[str, str]:
    try:
        ping()
    except Exception as exc:  # noqa: BLE001  (ScannerUnavailable, or anything else the client raises)
        return {"name": "scanner", "status": "down", "detail": f"ClamAV did not answer: {exc}"[:300]}
    return {"name": "scanner", "status": "up", "detail": "ClamAV answered PING"}


def _storage(storage: StorageUsage, warn_percent: int) -> dict[str, str]:
    try:
        used = storage.used_bytes()
    except OSError as exc:
        return {"name": "storage", "status": "down", "detail": f"Cannot read storage: {type(exc).__name__}"}
    percent = 100 * used / storage.max_bytes
    status = "down" if used >= storage.max_bytes else "degraded" if percent >= warn_percent else "up"
    return {"name": "storage", "status": status, "detail": f"{percent:.0f}% of the limit used"}


def _worker(s: Session, now: datetime, cfg: HealthSettings) -> dict[str, str]:
    stuck_before = now - timedelta(seconds=cfg.max_queue_wait_seconds)
    oldest = s.execute(select(func.min(JobRow.run_after)).where(
        JobRow.run_after <= stuck_before, JobRow.locked_by.is_(None))).scalar_one()
    if oldest is not None:
        return {"name": "worker", "status": "down",
                "detail": f"A due job has waited {_minutes((now - oldest).total_seconds())} unclaimed"}
    expired = s.execute(select(func.count(JobRow.id)).where(
        JobRow.locked_by.is_not(None), JobRow.locked_until < now)).scalar_one()
    if expired:
        jobs = "1 claimed job is" if expired == 1 else f"{expired} claimed jobs are"
        return {"name": "worker", "status": "degraded", "detail": f"{jobs} past the lock time"}
    return {"name": "worker", "status": "up", "detail": "No job waiting too long"}


# --- agents ---------------------------------------------------------------------------------


def agent_status(*, attempts: list[str], due_wait_seconds: float | None, dependencies: dict[str, str],
                 depends_on: tuple[str, ...], cfg: HealthSettings) -> tuple[str, str]:
    """(status, reason) for one agent step, from its attempts in the window (newest first)."""
    for name in depends_on:
        if dependencies.get(name) == "down":
            return "down", f"Needs {name}, which is down"
    recent = attempts[:cfg.down_after_failures]
    if len(recent) == cfg.down_after_failures and all(a == StepStatus.RETRY.value for a in recent):
        return "down", f"The last {len(recent)} attempts all failed"
    failures = sum(a == StepStatus.RETRY.value for a in attempts)
    if attempts and failures / len(attempts) >= cfg.degraded_failure_rate:
        return "degraded", f"{failures} of {len(attempts)} attempts failed in the last {cfg.window_minutes} min"
    if due_wait_seconds is not None and due_wait_seconds > cfg.max_queue_wait_seconds:
        return "degraded", f"A due job has waited {_minutes(due_wait_seconds)}"
    for name in depends_on:
        if dependencies.get(name) == "degraded":
            return "degraded", f"Needs {name}, which is degraded"
    if not attempts and due_wait_seconds is None:
        return "idle", f"No attempts in the last {cfg.window_minutes} min"
    return "healthy", f"{len(attempts)} attempt{'s' if len(attempts) != 1 else ''}, {failures} failed"


def check(s: Session, *, now: datetime, ping_scanner: Callable[[], None], storage: StorageUsage,
          warn_percent: int, cfg: HealthSettings) -> dict[str, Any]:
    """E9's response (backend-design.md §3.4)."""
    deps = [_database(s), _scanner(ping_scanner), _storage(storage, warn_percent), _worker(s, now, cfg),
            {"name": "llm", "status": "not_configured", "detail": "No LLM provider is connected (Q-13)"}]
    dep_status = {d["name"]: d["status"] for d in deps}
    since = now - timedelta(minutes=cfg.window_minutes)

    recent: dict[tuple[str, str], list[str]] = {}
    for wf, step, status in s.execute(
            select(WorkflowRunRow.workflow, WorkflowStepRow.step, WorkflowStepRow.status)
            .join(WorkflowRunRow, WorkflowRunRow.id == WorkflowStepRow.run_id)
            .where(WorkflowStepRow.finished_at > since, WorkflowStepRow.finished_at <= now)
            .order_by(WorkflowStepRow.finished_at.desc(), WorkflowStepRow.id.desc())):
        recent.setdefault((wf, step), []).append(status)
    last_ok = {(wf, step): t for wf, step, t in s.execute(
        select(WorkflowRunRow.workflow, WorkflowStepRow.step, func.max(WorkflowStepRow.finished_at))
        .join(WorkflowRunRow, WorkflowRunRow.id == WorkflowStepRow.run_id)
        .where(WorkflowStepRow.status.in_(_SUCCESS), WorkflowStepRow.finished_at <= now)
        .group_by(WorkflowRunRow.workflow, WorkflowStepRow.step))}
    oldest_due = {(wf, step): t for wf, step, t in s.execute(
        select(WorkflowRunRow.workflow, JobRow.step, func.min(JobRow.run_after))
        .join(WorkflowRunRow, WorkflowRunRow.id == JobRow.run_id)
        .where(JobRow.run_after <= now, JobRow.locked_by.is_(None))
        .group_by(WorkflowRunRow.workflow, JobRow.step))}

    agents = []
    for wf in sorted(registered_names()):
        for st in get_workflow(wf).steps:
            key = (wf, st.name)
            attempts = recent.get(key, [])
            due = oldest_due.get(key)
            wait = (now - due).total_seconds() if due is not None else None
            depends_on = DEPENDS_ON.get(st.name, ())
            status, reason = agent_status(attempts=attempts, due_wait_seconds=wait, dependencies=dep_status,
                                          depends_on=depends_on, cfg=cfg)
            failures = sum(a == StepStatus.RETRY.value for a in attempts)
            ok_at = last_ok.get(key)
            agents.append({
                "workflow": wf, "step": st.name, "status": status, "reason": reason,
                "attempts_last_window": len(attempts),
                "failure_rate": round(failures / len(attempts), 3) if attempts else None,
                "last_success_at": ok_at.isoformat() if ok_at else None,
                "oldest_due_seconds": int(wait) if wait is not None else None,
                "depends_on": list(depends_on),
            })

    worst = max([_RANK[d["status"]] for d in deps] + [_RANK[a["status"]] for a in agents])
    return {"checked_at": now.isoformat(), "overall": _OVERALL[worst], "dependencies": deps, "agents": agents}
