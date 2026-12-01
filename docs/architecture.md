# Architecture overview

Written 2026-11-28 for the final milestone. The full design of the stage-agent workflow is in
`docs/design/architecture.md`; this page is the short overview the handout asks for (3a), centred
on the two milestone stories, S-1 (status pipeline) and S-3 (ranked applicants).

![Parts of the system: the browser, the portal page and the API in one app container, PostgreSQL, the worker and other services](architecture-diagram.png)

Source of the diagram: [`architecture-diagram.svg`](architecture-diagram.svg) (rendered to PNG).

## The parts

| Part | What it is | Where |
| --- | --- | --- |
| Page | Server-rendered HTML portal (Jinja2 templates, plain forms, no JavaScript). Each page action calls the same Python function the matching API endpoint uses, in process. | `src/jobsboard/web/` |
| API | FastAPI JSON API: sign-in, postings, applying, S-1 stage moves and pipeline, S-3 ranked list, and the support admin's workflow monitor and agent health (S-19). Pydantic request models, role checks, domain rules. | `src/jobsboard/api.py`, `src/jobsboard/auth/` |
| Domain | Pure Python rules: `pipeline.py` (S-1 transitions), `ranking.py` (S-3 order and flag). | `src/jobsboard/` |
| Database | PostgreSQL 18 in Docker, data in the `pgdata` volume so it survives a restart; schema from Alembic migrations; also the job queue for the worker. | `compose.yaml`, `src/jobsboard/db/` |
| Worker | The Conductor and agents AG-1 to AG-9: scan, read and score uploaded resumes. Gauge (AG-6) writes the fit scores that S-3 ranks. | `src/jobsboard/worker.py`, `src/jobsboard/agents/` |
| Outside services | ClamAV (virus scan), Mailpit (alert email in development), local file storage. No LLM API is configured (Q-13), so the LLM steps use their rule-based fallback. | `compose.yaml` |

Everything starts with one command (`make up`, or `docker compose up -d`).

## One request, from click to database and back (S-1, AC-1)

A recruiter on the posting page (`/recruiter/postings/{id}`) picks "Screened" in the row of an
applicant at Applied and clicks **Move**. The browser posts the form (`to_stage=Screened`, the
CSRF token, the session cookie) to `POST /recruiter/applications/{id}/stage`. The portal route in
`web/routes.py` checks the session, the CSRF token and the recruiter role, turns the form value
into a `Stage` (an unknown name is shown as a 422 error), and calls `api.change_stage` with a
`SqlApplicationStore` on a new database transaction. `move_stage` in `pipeline.py` loads the
application with `SELECT ... FOR UPDATE` (so a second, concurrent move waits), checks that
Screened is in `allowed_next(Applied)` (INV-3), and saves the new stage; the same transaction
records a `stage_changed` notification for the applicant. PostgreSQL commits, checking
`ck_applications_stage` (INV-1). The route answers 303 to the posting page with "Stage changed.",
the browser follows it, and the page reads the pipeline (`api.pipeline`) and the ranked list
(`api.ranked`) from the database again, now listing the applicant under Screened. Had the move
been refused (say Applied to Interview), `move_stage` raises `InvalidTransition`, the transaction
rolls back so nothing changes (INV-4), and the page is shown again with status 409 and the error.
A client of the JSON API gets the same rule through `POST /applications/{id}/stage`.

## Quality attributes that matter most

1. **Data integrity.** Recruiters said the stage data was wrong often enough that they rebuilt a
   weekly report by hand (E-5) and spent 30 hours cleaning an audit export (E-6). If the pipeline
   can hold an impossible stage or a skipped step, the product fails at the one thing it is for.
   So every rule is enforced in the backend or the database (INV-1 to INV-11), refused requests
   change nothing, and concurrent moves are serialized by a row lock.
2. **Fairness and explainability of the ranking.** A recruiter must be able to trust that nobody
   missing a required skill is ranked above someone who has them all, and that no applicant is
   silently dropped (S-3 R3, R5; E-11 to E-14). The order is deterministic (ties by apply time,
   then id), the flag says why, and unscored applicants are listed last rather than hidden.
3. **Privacy of applicant data.** Applicants are employees applying internally; their current
   manager must not learn of an application (S-5), and UK and EU applicants are covered by GDPR
   (S-16, S-17). Hence recruiter-only views (INV-11), hashed session tokens, no names or emails in
   logs, and erasure on request (S-9).

## Decisions

- [ADR 0001: PostgreSQL for the data and the job queue](adr/0001-postgresql-for-data-and-job-queue.md)
- [ADR 0002: The stage rule is enforced in backend code, backed by a database check](adr/0002-stage-rule-in-backend-code.md)
- [ADR 0003: Agent health is computed on read from the Conductor's tables](adr/0003-agent-health-computed-on-read.md) (proposed, S-19)
