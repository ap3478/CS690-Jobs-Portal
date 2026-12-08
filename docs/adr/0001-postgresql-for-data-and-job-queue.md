# ADR 0001: PostgreSQL for the data and the job queue

**Status:** accepted (2026-11-15, final phase plan v2 §3; recorded as an ADR 2026-11-28).

## Context

In Milestone 1, S-1 kept applications in an in-memory store (S-1 D3): everything was lost when
the server stopped. The final system must keep its data across a restart, run on a laptop from a
fresh clone with one command, and serve several people at once (recruiters moving stages while
the worker scores resumes). Uploaded resumes are processed in the background by agents, so the
system also needs a queue of jobs that survives a crash and is never run twice at the same time.
The handout suggests SQLite for the backend; the team considered it.

Forces: data integrity (stage rules, one application per person per posting, concurrent moves),
privacy (erasure must remove everything in one place), ease of change (one stack the team knows),
and setup cost for a fresh clone.

## Options

| Option | Data integrity | Concurrency (app + worker) | Ease of change | Fresh-clone setup |
| --- | --- | --- | --- | --- |
| A. SQLite file, no queue (background tasks in process) | CHECK and UNIQUE constraints, but one writer at a time; jobs lost on crash | Poor: one writer; no row locks | Simple | Easiest: no service |
| B. **PostgreSQL in Docker, also used as the job queue** (`SELECT ... FOR UPDATE SKIP LOCKED`) | Constraints, foreign keys, row locks; jobs and data in one transaction | Good: many writers, row locks | One database to learn; Alembic migrations | One `docker compose up` |
| C. PostgreSQL plus a message broker (Redis or RabbitMQ) | As B for data; jobs live outside the data's transactions | Good | Two systems, two failure modes | Another container and settings |

## Decision

Option B: PostgreSQL 18 in Docker holds all application data and is also the job queue for the
worker. The app and the worker are containers in the same Compose file; the database is not
installed on the host. PostgreSQL was named in the team's project proposal, and plan v2
(`docs/plans/implementation_plan_v2.md` §3, "Database": "It also serves as the job queue")
confirmed it and added the queue. Aditya Pothuri made
the call on 2026-11-15, in plan v2 (recorded here by Abraham Eapen on 2026-12-08). Claude Code
drafted the options and their trade-offs; the choice was the team's.

## Consequences

- Easier: a stage move and its notification are written in one transaction, so either both
  happen or neither; a row lock serializes concurrent moves of one application (INV-3, INV-4);
  rules such as one application per posting are database constraints (INV-6), so they hold for
  any caller; the worker claims jobs safely without a broker; data survives a restart in the
  `pgdata` volume.
- Harder: every developer and the CI need Docker or a PostgreSQL service (tests run against a
  real `jobsboard_test` database, which is slower than SQLite in memory); migrations must be
  written for every schema change; the tests cannot run on a machine with neither Docker nor
  PostgreSQL.
- Cost later: if the job volume grows a lot, a queue in the database may need to move to a real
  broker, and the job tables would need to be migrated. Deploying needs a managed PostgreSQL.
