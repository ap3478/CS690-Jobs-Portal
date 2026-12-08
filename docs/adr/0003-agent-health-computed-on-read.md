# ADR 0003: Agent health is computed on read from the Conductor's tables

**Status:** accepted 2026-12-08 by the team (recorded by Abraham Eapen); proposed 2026-12-01 (S-19,
ledger entries 95 and 96), when the product owner (ap3478) approved the plan and its thresholds.

## Context

S-19 asks for an IT/support view that says whether each agent is healthy, degraded or down, and
whether the services the agents need are reachable (ClamAV, file storage, the worker, the
database, the LLM). The Conductor already records every step attempt in `workflow_steps` and the
queue in `jobs` (ADR 0001), so most of the signal exists. What is missing is a way to tell a
stopped worker from a quiet one, and a live check of ClamAV. The view must never show personal
data (INV-16, INV-17) and must not slow the agents down.

## Options

| Option | Accuracy | Cost to build and run | Ease of change |
| --- | --- | --- | --- |
| A. **Compute on each page load: read recent attempts and the queue, ping ClamAV once, check storage use** | Good: uses the real outcomes; a stopped worker shows as due jobs nobody claims | No new table or process; one ClamAV ping (2 s timeout) per load | Thresholds are settings; rules in one module (`orchestrator/health.py`) |
| B. Worker writes a heartbeat row every few seconds; a health table updated by each agent | Best for "is the worker alive" | New table, migration and writes on every step; more to test | Two places to change (writer and reader) |
| C. Outside monitoring (Prometheus exporter and Grafana) | Best for history and alerts | New services, containers and setup; more than the course project needs | Separate configuration language |

## Decision

Option A. It needs no new table, no change to the worker, and no new service, and it reads only
named columns, so outputs and hashes are never touched. A stopped worker is caught by the queue
rule (a due job unclaimed for 5 minutes). Claude Code proposed it in the plan; ap3478 approved
the plan on 2026-12-01.

## Consequences

- Easier: health always matches the run history the monitor shows; tests insert rows and set the
  clock, with no worker running; thresholds change through settings.
- Harder: the page waits up to the ClamAV ping timeout when ClamAV is down. There is no history
  of health over time and no alert; someone has to look at the page.
- Cost later: if alerts or long history are needed (S-19 OQ-1), move to option B or C. The
  per-agent statistics are computed on every request, so a very large `workflow_steps` table
  would need an index on `finished_at` or a summary table.
