"""Worker process: `python -m jobsboard.worker` (architecture.md §4.3).

Claims due jobs from PostgreSQL and runs them. Several workers may run at once; SKIP LOCKED
and `locked_until` keep them from running the same job.
"""
from __future__ import annotations

import argparse
import logging
import os
import socket
import time
from datetime import UTC, datetime

import jobsboard.orchestrator.document_workflow  # noqa: F401  (registers the document workflow)
import jobsboard.orchestrator.erasure_workflow  # noqa: F401  (registers the erasure workflow)
import jobsboard.orchestrator.notification_workflow  # noqa: F401  (registers the notification workflow)
from jobsboard import settings
from jobsboard.adapters.context import build_context
from jobsboard.adapters.mail import Mailer, build_mailer
from jobsboard.agents.base import AgentContext
from jobsboard.erasure import check_deadlines, check_retention
from jobsboard.orchestrator.runner import claim_job, execute_job
from jobsboard.orchestrator.workflows import registered_names

log = logging.getLogger(__name__)


def worker_id() -> str:
    return f"{socket.gethostname()}:{os.getpid()}"


def run_once(wid: str, ctx: AgentContext) -> bool:
    """Run one due job of a workflow this process knows. Returns False when there was none."""
    names = registered_names()
    if not names:
        return False
    claimed = claim_job(wid, workflows=names)
    if claimed is None:
        return False
    execute_job(claimed, ctx=ctx)
    return True


class PeriodicChecks:
    """S-9 D7, D8: the retention check (hourly) and the erasure deadline check (every minute).
    A failing check is logged and tried again next time; it never stops the worker."""

    DEADLINE_SECONDS = 60

    def __init__(self, mailer: Mailer | None) -> None:
        self._mailer = mailer
        self._next_retention = 0.0
        self._next_deadline = 0.0

    def run_due(self, monotonic: float) -> None:
        clock = lambda: datetime.now(UTC)  # noqa: E731
        if monotonic >= self._next_retention:
            self._next_retention = monotonic + settings.RETENTION_CHECK_SECONDS
            try:
                check_retention(now=clock)
            except Exception:  # noqa: BLE001
                log.exception("retention check failed")
        if monotonic >= self._next_deadline:
            self._next_deadline = monotonic + self.DEADLINE_SECONDS
            try:
                check_deadlines(now=clock, mailer=self._mailer)
            except Exception:  # noqa: BLE001
                log.exception("erasure deadline check failed")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m jobsboard.worker")
    parser.add_argument("--once", action="store_true", help="run at most one job, then exit")
    parser.add_argument(
        "--idle-seconds", type=float, default=1.0, help="sleep when no job is due"
    )
    args = parser.parse_args(argv)
    from jobsboard.logging_setup import configure as configure_logging

    configure_logging()  # jobsboard.* INFO lines to stderr (docker compose logs worker)

    # Workflows register themselves when their module is imported (the document workflow above);
    # each new one is imported at the top of this file as its agents are built.
    wid = worker_id()
    ctx = build_context()
    from jobsboard.agents.extraction import log_tesseract_version

    log_tesseract_version()  # S-14, AG-3 R11
    if args.once:
        run_once(wid, ctx)
        return 0
    checks = PeriodicChecks(build_mailer())
    while True:
        checks.run_due(time.monotonic())
        if not run_once(wid, ctx):
            time.sleep(args.idle_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
