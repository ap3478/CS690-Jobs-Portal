# AGENTS.md — standing instructions for AI coding tools

These rules apply to every AI coding session in this repository (Claude Code, Copilot, or any other agent).

## Stack
- Language: Python 3.12 (3.11+ supported).
- Framework: FastAPI for the HTTP API and the server-rendered portal (Jinja2); plain Python dataclasses and Enums for the domain.
- Database: PostgreSQL (in Docker), SQLAlchemy models, Alembic migrations in `src/jobsboard/db/migrations/`.
- Tests: pytest, using FastAPI's `TestClient` (httpx) for HTTP tests; pytest-cov for coverage, Hypothesis for property tests, mutmut for mutation testing.
- Source lives in `src/jobsboard/`; tests live in `tests/`.

## Commands (README "Run it"; the fresh-clone check is `evidence/final/fresh-clone.md`)
| Action | Command |
| --- | --- |
| Install (venv, pinned dependencies, `.env` from `.env.example`) | `make install` |
| Start the whole system (database, API and portal, worker) in Docker | `make up` |
| Load demo data (offices and accounts) | `make seed` |
| Run every test, with the 80% coverage gate | `make test` |
| Run only the locked API tests | `make test-api` |
| Stop everything (data is kept) | `make down` |

Without make: `python -m pytest -q` runs every test once the database is up
(`docker compose up -d db`). Run the tests before you say a task is done, and report the exact
output.

## Backend design and the API contract
- The data model, the INV rules (INV-1, INV-2, ...) and the API contract are in
  **`docs/backend-design.md`**. The generated description is `docs/openapi.json`
  (`make openapi`).
- **The agent changes the contract only after the team has changed it first.** If a task needs a
  new endpoint, field, status code or error, or a different one, stop and say so. A team member
  edits `docs/backend-design.md` (and the design doc) in its own commit with a ledger entry; only
  then does the test change, and only then the code (handout 4e).
- Every INV rule is enforced where `docs/backend-design.md` says: a database constraint, the
  request model, or a check in backend code. Never only in the page.

## Subagents (`.claude/agents/`)
- `test-writer`: writes tests from ACs, INV rules and the contract; never edits `src/`.
- `reviewer`: reviews a finished task's diff and writes a findings report; never edits.
- `contract-checker`: compares the page and the backend routes with the contract; read-only.
Name the subagent in the ledger entry's `tool` field when one did the work.

## Workflow rules
1. **Show a plan and wait.** Before editing any file, list the files you will change and what you will change in each, then stop and wait for explicit approval from a human team member.
2. Work on one bounded task at a time. A task implements one acceptance criterion from a design doc in `docs/design/`, or one AC or INV rule from `docs/backend-design.md`. Commit messages name the task and its IDs, for example `task 2: refuse a skipped stage (INV-3, AC-2)`.
3. Change only the files the task prompt names.
4. Stop when the check named in the task prompt passes. Do not continue to the next task on your own.
5. If the design doc does not answer something you need, **stop and ask**. Never invent a value for anything listed as an open question in section 8 of a design doc, or as a Q entry in `evidence/evidence_log.md`.

## Files and folders you must not change
- `tests/` — tests are written from acceptance criteria before the code. Never change an expected value, delete a test, or remove a skip marker to make code pass. If you think a test is wrong, stop and say why.
- Locked tests (also denied in `.claude/settings.json`, and guarded against shell writes by the hook `.claude/hooks/protect_locked_tests.py`): `tests/api/` (tag `final-tests-locked`) and the Milestone 1 acceptance tests `tests/test_s1_pipeline.py` and `tests/test_s3_ranking.py`. Only a team member edits them, by hand, with a ledger entry naming who and why. Do not write them through the shell (`sed -i`, redirects, `cp`, `git restore`, a script) either.
- `docs/backend-design.md` and `docs/openapi.json` — the contract (see above).
- `docs/design/`, `backlog/`, `evidence/`, `docs/interviews/` — requirements and evidence are owned by the team.
- `LEDGER.md` and `prompts/` — the team writes these.
- `requirements.txt` — ask before adding a dependency.
- `AGENTS.md`, `CLAUDE.md` and `.claude/` — the team changes these.

## Code conventions
- Type hints on every function parameter and return value.
- Domain errors are exception classes in the domain module. The API turns them into the HTTP status codes and JSON bodies given in the design doc.
