"""Worker process: `python -m jobsboard.worker` (architecture.md §4.3).

Claims due jobs from PostgreSQL and runs them. Several workers may run at once; SKIP LOCKED
and `locked_until` keep them from running the same job.
"""
from __future__ import annotations

import argparse
import os
import socket
import time

from jobsboard.adapters.context import build_context
from jobsboard.agents.base import AgentContext
from jobsboard.orchestrator.runner import claim_job, execute_job
from jobsboard.orchestrator.workflows import registered_names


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m jobsboard.worker")
    parser.add_argument("--once", action="store_true", help="run at most one job, then exit")
    parser.add_argument(
        "--idle-seconds", type=float, default=1.0, help="sleep when no job is due"
    )
    args = parser.parse_args(argv)

    # Workflows register themselves when their module is imported. None are defined yet;
    # each is added here as its agents are built (Phase 1).
    wid = worker_id()
    ctx = build_context()
    if args.once:
        run_once(wid, ctx)
        return 0
    while True:
        if not run_once(wid, ctx):
            time.sleep(args.idle_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
