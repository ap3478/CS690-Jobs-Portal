# Internal Jobs Board Portal — CS 690 Project

An internal jobs board for a global company with a US headquarters and UK and EU offices. HR recruiters post roles, employees apply with a resume, and recruiters move each applicant through a status pipeline (Applied → Screened → Interview → Offer, or Rejected or Withdrawn), and a hiring manager compares the shortlisted candidates. Each application is processed by a chain of small **stage agents** that store the file, scan it, read it, protect personal data under UK or EU GDPR, score the applicant's fit and keep everyone informed. A recruiter makes every decision.

Team: Ketan Verma, Aditya Pothuri, Abraham Eapen.

This repository (`ap3478/CS690-Jobs-Portal`) is the project's home from the final phase on. It continues `ap3478/CS690-Project` with its full history; Milestone 1 ends at commit `bb755b7`.

## Status

| Phase | What exists |
| --- | --- |
| Milestone 1 (commit `bb755b7`) | S-1 status pipeline built and tested; S-3 ranking designed with skipped tests. |
| Final phase | Built: all 19 backlog stories (AC-1 to AC-37 pass), the stage-agent workflow below, the portal (web pages for applicants, recruiters, hiring managers and support admins), the sign-in limit (A-22), and the IT/support workflow monitor with agent health (S-19, added 2026-12-01). Designed in `docs/design/`, planned in `docs/plans/implementation_plan_v2.md`; tests and CI as below. |

## Run it

Prerequisites (versions this was checked with):

| Tool | Version | Check |
| --- | --- | --- |
| Python | 3.11 or later (developed on 3.12) | `python3 --version` |
| Docker with Compose v2 | Docker Engine 24 or later / Docker Desktop 4.x, Compose 2.20 or later | `docker compose version` |
| GNU make | 3.81 or later (on macOS it comes with the Command Line Tools: `xcode-select --install`; on Ubuntu, including WSL, it may be missing: `sudo apt install -y make`; on Windows use WSL or Git Bash) | `make --version` |
| git | any recent | `git --version` |

Get the code (the repository is private; your GitHub account needs access, and the SSH form needs
an SSH key on GitHub):

```bash
git clone git@github.com:ap3478/CS690-Jobs-Portal.git   # or https://github.com/ap3478/CS690-Jobs-Portal.git
cd CS690-Jobs-Portal
```

Then one command each, in this order:

| Action | Command | What it does |
| --- | --- | --- |
| Install everything | `make install` | Creates `.venv`, installs the pinned `requirements.txt`, and creates `.env` from `.env.example` with a fresh `ERASURE_HASH_KEY` (an existing `.env` is left alone). |
| Start the whole system (page and backend) | `make up` | Builds the image and starts PostgreSQL, ClamAV, Mailpit, the migrations, the API and portal, and the worker in Docker, and waits until the API answers. The first start downloads ClamAV signatures (a few minutes). On the first run Compose may print `Error pull access denied for jobsboard` once: it tries to pull the local `jobsboard:dev` image before building it, and the build then succeeds, so ignore that line. Portal: <http://localhost:8000/>; API docs: <http://localhost:8000/docs>. |
| Load demo data | `make seed` | Adds the demo offices and the seven `@example.com` accounts (password: `JOBSBOARD_SEED_PASSWORD` in `.env`). Safe to run again. |
| Run every test | `make test` | Starts the database if needed and runs all tests (unit, acceptance, `tests/api/`, characterization, property) against the separate `jobsboard_test` database, failing below 80% line coverage. |

Also: `make down` stops everything (data is kept in Docker volumes), `make restart` restarts the
API, portal and worker, `make demo` runs the narrated walkthrough, `make coverage` saves the
coverage reports, `make mutation` runs mutation testing, and `make lock-check` checks the locked
tests. Every target is a plain command in the `Makefile`; without make, run those commands by
hand. Dependencies are pinned with exact versions in `requirements.txt`; every setting is listed
in `.env.example`, and `.env` is never committed.

Known setup issues (found in the fresh-clone checks; LEDGER 92, 106):

- **Intel Mac:** `mutmut==3.9.0` needs `libcst` 1.9.0 or later, which has no Intel macOS build and
  fails to build from source there, so `make install` stops. The fresh-clone check on an Intel
  Mac installed without `mutmut` (and with `argon2-cffi-bindings` held at 25.1.0); `make mutation`
  then cannot run.
- **Port 5433 already in use** (another PostgreSQL): the `db` container stays at "Created". Publish
  it on another port in an untracked `compose.override.yaml` (for example `127.0.0.1:5434:5432`)
  and change `5433` to that port in both database URLs in `.env`.
- **WSL2:** `tests/test_login_limit.py::test_attempts_while_locked_do_not_extend_it` failed once
  (`assert 902 <= 901`) and passed on every re-run; run the tests again if it fails.

## Try the story

Both milestone stories, S-1 (status pipeline) and S-3 (ranked applicants), through the page, the
API and the database, including a restart. After `make up` and `make seed`, open
<http://localhost:8000/>. Every account's password is `JOBSBOARD_SEED_PASSWORD` from `.env`.

1. Sign in as `recruiter.us@example.com`. **New posting**: title "Market data engineer", any
   description, level "Senior", location "New York", office New York, required skills
   `Java, kdb+`, preferred `SQL`. **Create posting**; you land on the posting's page. Sign out.
2. Sign in as `applicant.us@example.com`. **Jobs** → the posting → tick the privacy notice →
   **Apply** → upload a Word or PDF resume that mentions Java, kdb+ and SQL. Sign out. Do the same
   as `applicant.uk@example.com` with a resume that mentions only Java and SQL.
3. Wait a few seconds for the worker to scan, read and score the resumes, then sign in as the
   recruiter and open the posting (**Postings** → the title).
   - **S-3:** the **Ranked list** shows the US applicant (meets the minimum) above the UK
     applicant, who is flagged "Does not meet minimum" with kdb+ missing, whatever their scores
     (AC-6, AC-8). The flagged applicant is still in the list and still under Applied.
   - **S-1:** in **Pipeline**, move the US applicant to **Screened** (AC-1). The drop-down offers
     only the allowed next stages, so the page cannot ask for a skip; the API refuses one with 409
     (AC-2: `POST /applications/{id}/stage` with `{"to_stage": "Interview"}` from Applied, try it
     at <http://localhost:8000/docs>). Move the UK applicant to **Rejected** (AC-3); it leaves
     the ranked list, and a Rejected applicant has no Move form at all (AC-4).
4. Restart and check the data is still there: `make restart` (or `docker compose restart app
   worker`; `make down` then `make up` also keeps the data), then reload the posting page and
   sign in again if asked. The stages and the ranked list are unchanged, and each applicant's
   **My applications** shows their stage.

Screenshots of each visible outcome, taken after a restart, are in
[`evidence/final/screens/`](evidence/final/screens/) with notes on how they were made.

## See it in action (one command)

With Docker running and `.env` filled in (`cp .env.example .env`; set `COMPOSE_DB_PASSWORD`, `JOBSBOARD_SEED_PASSWORD` and `ERASURE_HASH_KEY`, see [Install](#install)):

```bash
./demo.sh
```

It starts everything in Docker (database, ClamAV, Mailpit, migrations, app, worker), seeds the `@example.com` demo accounts, and runs a narrated walkthrough against the live API: a posting with an assigned hiring manager; three employees (US, UK, Ireland) applying after the privacy notice; a Word resume, an OCR'd PNG scan, and a UK resume held for review and approved through `POST /workflow-runs/{run_id}/approve`; scores, explanations and the ranked list; the manager's comparison with their own report hidden; a rejection with the stage reached and a feedback contact, a withdrawal, and an erasure; and the applicants' notices. The first run takes a few minutes (building the image and downloading ClamAV signatures). Afterwards the system keeps running: open the portal at <http://localhost:8000/> and sign in as `recruiter.us@example.com`, `applicant.us@example.com`, `applicant.uk@example.com`, `manager.us@example.com` or `support.admin@example.com` (the workflow monitor) with the seed password from your `.env`; explore the JSON API at <http://localhost:8000/docs>; read alert emails at <http://localhost:8025>; stop with `docker compose down`.

The portal ([design](docs/design/portal.md)) is server-rendered HTML with plain forms and no JavaScript: applicants browse jobs, read the privacy notice and apply, upload resumes, withdraw or erase; recruiters create postings, work the ranked list and pipeline, and approve or refuse held resumes; hiring managers compare their shortlisted candidates.

## End-to-end architecture

The portal is one FastAPI app. Anything slow or risky (scanning, reading files, LLM calls, erasure) runs as **agents** in a background worker, coordinated by the **Conductor** (the orchestrator). PostgreSQL holds the data and is also the job queue, so there is no message broker. Everything runs in Docker Compose: the database, ClamAV, the app and the worker are containers, and the database is not installed on the host. Full design: [`docs/design/architecture.md`](docs/design/architecture.md).

```mermaid
flowchart TB
    subgraph Users
        R[HR recruiter]
        A[Employee / applicant]
        H[Hiring manager]
        S[IT / support admin]
    end

    subgraph Portal["Portal (FastAPI + Jinja2)"]
        UI[Web UI and JSON API<br/>auth and roles, postings,<br/>S-1 pipeline rules, ranked list,<br/>workflow page, erasure request,<br/>workflow monitor and agent health]
    end

    subgraph Worker["Worker process"]
        C{{Conductor<br/>orchestrator}}
        AG1[Porter · AG-1]
        AG2[Sentinel · AG-2]
        AG3[Scribe · AG-3]
        AG4[Warden · AG-4]
        AG5[Scout · AG-5]
        AG6[Gauge · AG-6]
        AG7[Narrator · AG-7<br/>stretch]
        AG8[Herald · AG-8]
        AG9[Sweeper · AG-9]
    end

    subgraph Data["Data and services (Docker containers and volumes)"]
        DB[(PostgreSQL in Docker<br/>app data, job queue,<br/>workflow runs and steps,<br/>audit log)]
        FS[(File storage on local disk<br/>quarantine/ then clean/)]
        AV[ClamAV in Docker]
        LLM[LLM API<br/>redacted text only]
    end

    R & A & H & S --> UI
    UI -- start workflow --> DB
    C -- claim job / record step --> DB
    C --> AG1 & AG2 & AG3 & AG4 & AG5 & AG6 & AG7 & AG8 & AG9
    AG1 --> FS
    AG2 --> AV
    AG2 --> FS
    AG3 --> FS
    AG5 -.optional.-> LLM
    AG7 -.optional.-> LLM
    AG9 --> FS
    UI -- read results --> DB
```

### Rules every agent follows

- **One job each.** An agent takes a typed input and returns a typed output plus a status: `ok`, `retry`, `reject` (refuse, e.g. malware) or `needs_review` (a person must look).
- **Safe to re-run.** Running an agent twice on the same input changes nothing more, so the Conductor can retry it.
- **No agent decides an outcome.** Agents store, scan, redact, score, flag or refuse a file. Only a recruiter moves an applicant's stage.
- **LLMs see redacted text only,** and only Scout and Narrator (plus Warden's optional classifier) may call one. Every LLM step has a non-LLM fallback and is mocked in tests.
- **The Conductor records every step,** retries temporary failures three times with backoff, pauses for review, and cancels a run if the applicant asks for erasure.

## Workflow monitor and agent health (IT and support)

Sign in as `support.admin@example.com` to open **Workflow monitor** (`/admin/workflows`). The page is read only and covers every application:

- **Agent health.** One card per service (database, ClamAV, file storage, worker and queue, LLM) and one per agent step, each Healthy, Degraded, Down or Idle with the reason, failure rate and last success.
- **Runs by status** and the number of queued jobs.
- **Per-agent table:** attempts, pass rate, retries, rejections, reviews, average and slowest time.
- **Recent runs**, each with a colour-coded strip of its steps (passed, retrying, failed, needs review, queued, not reached) and every attempt on request.

It never shows resume text, step outputs, input hashes or applicant names. The thresholds are settings (`HEALTH_*` in `.env.example`, A-23). JSON: `GET /admin/workflow-runs` and `GET /admin/health`. Design: [`docs/design/S-19.md`](docs/design/S-19.md), [ADR 0003](docs/adr/0003-agent-health-computed-on-read.md).

## Workflows

### Document workflow (one run per uploaded resume)

```mermaid
flowchart LR
    U([Applicant uploads resume]) --> P[Porter<br/>AG-1<br/>store in quarantine]
    P --> S[Sentinel<br/>AG-2<br/>malware and active-content scan]
    S -- clean --> SC[Scribe<br/>AG-3<br/>extract text]
    S -- infected or macros --> X([Refused: file not shown to anyone])
    SC --> W[Warden<br/>AG-4<br/>redact, apply UK / EU / other rules]
    W -- special-category data found --> RV{{Recruiter reviews}}
    RV -- approve --> SO
    RV -- refuse --> X2([Run stopped])
    W -- ok --> SO[Scout<br/>AG-5<br/>extract skills]
    SO --> G[Gauge<br/>AG-6<br/>fit score, ranked list]
    G --> HE[Herald<br/>AG-8<br/>notify]
    G -.stretch.-> N[Narrator<br/>AG-7<br/>short explanation]
    HE --> D([Recruiter sees ranked list<br/>and decides])
```

### Other workflows

| Workflow | Trigger | Steps |
| --- | --- | --- |
| Posting change | A recruiter edits a posting's skills | Scout → Gauge for every application on that posting (stored text is reused; no re-scan) |
| Stage change | A recruiter moves an applicant (S-1 rules answer 200 or 409 at once) | The applicant's list shows the new label at once (S-2, A-19), and Herald sends them a notice; a rejection names the stage reached and the posting's recruiter to ask for feedback (S-13). It never tells the applicant's manager anything about the application (S-5) |
| Erasure | The applicant asks, or the retention date passes | Sweeper deletes everything, cancels running workflows, leaves an anonymized audit record |

## The agents

| ID | Name | What it does | Uses an LLM? | Stories | Design doc |
| --- | --- | --- | --- | --- | --- |
| — | **Conductor** (orchestrator) | Runs each workflow's steps in order, claims jobs from PostgreSQL, records every step, retries temporary failures (3 attempts), pauses runs for review, and cancels runs for erased applicants. Shows each step on the recruiter's workflow page, and every run and each agent's health on the support admin's workflow monitor (S-19). | No | S-18, S-19 | [`architecture.md`](docs/design/architecture.md) |
| AG-1 | **Porter** (intake) | Receives the upload, checks its real type by magic bytes (PDF, DOCX, and since S-14 JPEG or PNG), size and encryption, stores the exact bytes in `quarantine/`, and records the SHA-256 hash. | No | S-8, S-15 | [`AG-1.md`](docs/design/AG-1.md) |
| AG-2 | **Sentinel** (security scan) | Scans the quarantined file with ClamAV and structural checks (DOCX macros, PDF JavaScript, zip bombs). Clean files move to `clean/`; anything else is refused before any person or agent opens it. | No | S-15 | [`AG-2.md`](docs/design/AG-2.md) |
| AG-3 | **Scribe** (extraction) | Pulls plain text out of the clean PDF or DOCX, and since S-14 reads JPEG and PNG scans and image-only PDFs with Tesseract OCR (English); too little text goes to a recruiter's review. | No | S-8, S-14 | [`AG-3.md`](docs/design/AG-3.md) |
| AG-4 | **Warden** (compliance) | Picks the applicant's jurisdiction (UK, EU or other) from their office and the posting's office, checks the privacy notice was acknowledged, removes names and contact details, redacts and flags sensitive data, sets the retention date, and decides whether an LLM may be used. Every rule cites an official source. | Rules; optional classifier (stretch) | S-16, S-17 | [`AG-4.md`](docs/design/AG-4.md), [`compliance-sources.md`](docs/design/compliance-sources.md) |
| AG-5 | **Scout** (skill extraction) | Finds the applicant's skills in the redacted text, using an LLM where allowed or keyword rules otherwise. Drops any skill not actually in the text. | Yes, with rules fallback | S-4 | [`AG-5.md`](docs/design/AG-5.md) |
| AG-6 | **Gauge** (scoring) | Computes the 0–100 fit score and matched and missing skills, and flags anyone missing a required skill so they never rank above someone who meets the minimum. | No | S-4, S-3 | [`AG-6.md`](docs/design/AG-6.md) |
| AG-7 | **Narrator** (explanation, stretch) | Writes a short explanation of the fit from the score lists only (no resume text). Never blocks the workflow. | Yes | S-12 | [`AG-7.md`](docs/design/AG-7.md) |
| AG-8 | **Herald** (notification) | Sends in-app notices: application received, new application (to the posting's recruiter), stage changes, refused files, finished erasures. Never notifies the applicant's current manager about an application. | No | S-2, S-5 | [`AG-8.md`](docs/design/AG-8.md) |
| AG-9 | **Sweeper** (erasure) | Deletes the application's rows, files and its documents' workflow history within `ERASURE_MAX_MINUTES`, cancels its unfinished workflows, and leaves one audit record with no personal data. | No | S-9 | [`AG-9.md`](docs/design/AG-9.md) |

## Offices and data protection

Each employee and posting belongs to an office: the US headquarters, a UK office or an EU office. Warden applies UK GDPR (with the Data Protection Act 2018) or EU GDPR when either the applicant's office or the posting's office is in the UK or the EU/EEA, and a lighter baseline otherwise. The jurisdiction is fixed when the application is made and is never lowered. The rules and their official sources are in [`docs/design/AG-4.md`](docs/design/AG-4.md) and [`docs/design/compliance-sources.md`](docs/design/compliance-sources.md). No legal review was done; this is a course project, not legal advice.

## Milestone 1

At Milestone 1, one story was built, S-1 (status pipeline), and story S-3 (ranked applicants) was designed with skipped tests. Both, and every other backlog story, are built now (see Status).

## Requirements

- Python 3.11 or later (developed on 3.12)
- Docker with Docker Compose (developed on Docker Desktop 4.99). The database runs in Docker, not on your machine; no local PostgreSQL is needed.
- Dependencies pinned in `requirements.txt`

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cp .env.example .env               # database URLs and the Docker database password; git ignores it
```

Then set `ERASURE_HASH_KEY` in `.env` to a long random value (`python3 -c "import secrets; print(secrets.token_hex(32))"`). The app and the worker need it for erasure's keyed hashes (S-9 D2), and `docker compose` refuses to start them without it. Tests use their own test key.

## Database setup (PostgreSQL in Docker)

PostgreSQL runs only in Docker (`compose.yaml`, service `db`, image `postgres:18.4`). Its data lives in the Docker volume `pgdata`, and it is published on `127.0.0.1:5433` so tests and local tools can reach it.

```bash
docker compose up -d db migrate    # starts PostgreSQL and creates the tables
```

On the first start the volume is created with two databases: `jobsboard` (development; the `migrate` service runs `alembic upgrade head` on it) and `jobsboard_test` (tests; created by `docker/db-init/`). `JOBSBOARD_DATABASE_URL` in `.env` is what the app and `alembic` use; tests use `JOBSBOARD_TEST_DATABASE_URL` and migrate that database themselves (`conftest.py`), so they never touch development data. Either value can also be set as an environment variable, which wins over `.env`.

## Accounts and sign-in

There is no public sign-up: HR creates accounts. Load the demo company and staff into the development database once (run again any time; it changes nothing the second time):

```bash
PYTHONPATH=src python -m jobsboard.seed      # needs JOBSBOARD_SEED_PASSWORD in .env
```

| Email | Role | Office |
| --- | --- | --- |
| `recruiter.us@example.com` | recruiter | New York (HQ), US |
| `recruiter.uk@example.com` | recruiter | London, GB |
| `manager.us@example.com` | hiring manager | New York (HQ), US |
| `applicant.us@example.com` | applicant (manager: `manager.us`) | New York (HQ), US |
| `applicant.uk@example.com` | applicant | London, GB |
| `applicant.ie@example.com` | applicant | Dublin, IE |
| `support.admin@example.com` | support admin (workflow monitor only) | New York (HQ), US |

All use the password in `JOBSBOARD_SEED_PASSWORD`. Sign in with `POST /auth/login` (`{"email", "password"}`); the API sets an HttpOnly session cookie that lasts 8 hours. Moving a stage, the pipeline view and the workflow page are recruiter-only. The workflow monitor and agent health (`/admin/workflows`, `GET /admin/workflow-runs`, `GET /admin/health`) are support-admin-only and read only (S-19). HR admin: `PYTHONPATH=src python -m jobsboard.users add|set-password|move-office ...` (passwords are typed at a prompt).

## Run with Docker (the whole system)

```bash
docker compose up -d               # db, clamd, migrate, app and worker
docker compose ps                  # all healthy; migrate shows "exited (0)"
docker compose logs -f app worker  # follow the logs
docker compose down                # stop; data stays in the volumes
docker compose down -v             # stop and delete all data (database, files, signatures)
```

The app and the worker write their own lines (`jobsboard.*`: sign-in locks, stage changes, each agent's step) to `docker compose logs`, at INFO unless `LOG_LEVEL` in `.env` says otherwise (DEBUG, INFO, WARNING or ERROR). They hold ids and counts, never names, emails or file contents.

| Service | What it runs | Reachable from your machine |
| --- | --- | --- |
| `db` | PostgreSQL 18.4, data in volume `pgdata` | `127.0.0.1:5433` |
| `clamd` | ClamAV 1.5.3 (`clamav/clamav-debian`, runs on arm64 and amd64), signatures in volume `clamav-db` | `127.0.0.1:3310` |
| `mailpit` | Mailpit 1.33.0, catches the storage alert emails | `http://127.0.0.1:8025` |
| `migrate` | `alembic upgrade head`, then exits | — |
| `app` | the API (`uvicorn`) | `http://127.0.0.1:8000/docs` |
| `worker` | the Conductor's worker (`python -m jobsboard.worker`) | — |

The app and worker share the volume `storage` for uploaded files. The first `clamd` start downloads the virus signatures (about 300 MB) before it reports healthy.

## File storage and virus scanning

Uploaded files are stored on local disk only (in Docker: the `storage` volume; outside Docker: `var/storage/` by default, `JOBSBOARD_STORAGE_DIR`), capped at 2 GiB in total (`JOBSBOARD_STORAGE_MAX_BYTES`) and at 10 MB per file (`MAX_UPLOAD_MB`, A-12). There is no cloud storage. The security scan talks to a ClamAV daemon at `CLAMD_HOST`:`CLAMD_PORT` (default `127.0.0.1:3310`, the `clamd` container). Tests use a fake scanner; the one live ClamAV test runs only when `clamd` is up and is skipped otherwise. See `.env.example` for all settings.

## Storage alert emails

When an upload is refused because file storage is full, `ALERT_EMAIL_TO` gets a "storage is full" email (at most once an hour); after an upload leaves storage at 80% or more of its 2 GiB cap (`STORAGE_WARN_PERCENT`), it gets a warning (at most once a day). The emails hold only numbers, never names, filenames or resume text, and they never change or delay the upload's answer (A-14, `docs/design/S-8.md` R6).

In Docker the app sends them to **Mailpit**, a mail catcher: open `http://127.0.0.1:8025` to read them; nothing reaches a real inbox. `ALERT_EMAIL_TO` defaults to `alerts@example.com` there. For real delivery, set `ALERT_EMAIL_TO` and `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_STARTTLS` in your own `.env` (see `.env.example`); never commit them. Outside Docker no email is sent unless `ALERT_EMAIL_TO` is set.

## Run all the tests (one command)

```bash
docker compose up -d db clamd      # the database (required) and ClamAV (for the live test)
python -m pytest -q
```

Expected now: all tests pass. Without the `tesseract` program (installed in the Docker image and in CI) the 5 OCR tests are skipped, and without `clamd` running the live ClamAV test is skipped; each skip prints its reason.

## Run the API outside Docker (optional)

```bash
docker compose up -d db migrate
uvicorn jobsboard.api:app --app-dir src --reload
```

Then open `http://127.0.0.1:8000/docs`. (Stop the `app` container first if it is running, since both use port 8000.)

## CI and security checks

Every pull request to `main`, and every push to `main`, runs `.github/workflows/ci.yml`:

| Job | What it checks | Fails when |
| --- | --- | --- |
| `lint` | `ruff check .` with the rules in `ruff.toml` | any lint finding |
| `test` | `python -m pytest -q` against PostgreSQL and ClamAV service containers (the live ClamAV test runs) | any test fails |
| `security` | Trivy on the repository (dependencies, secrets, Dockerfile) and on the built Docker image (OS and Python packages, secrets) | any secret; any HIGH or CRITICAL vulnerability or misconfiguration that has a fix |

The `security` job writes a summary table on the run's page and keeps the full Trivy reports as the `scan-reports` artifact for 30 days. After each merge to `main`, the `record` job appends that run's summary to `scanresults.md`. Vulnerabilities with no fix available do not fail the check; they are listed, with reasons and approval, in `acceptedrisk.md` (review it when CI starts reporting new ones). A fixable finding can only be let through by adding its ID to `.trivyignore` with a reason.

Run the same scans locally with Docker:

```bash
docker run --rm -v "$PWD":/repo:ro aquasec/trivy:0.76.1 fs --scanners vuln,secret,misconfig /repo
docker build -t jobsboard:ci . && docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:0.76.1 image jobsboard:ci
```

(The first command also reads untracked local files such as `.env`; CI scans only what is committed.)

## Repository map

| Path | What it holds | Deliverable |
| --- | --- | --- |
| `docs/proposal_followup.md` | Approval items and scope changes since the proposal | 1 |
| `docs/interviews/` | Interview questions, raw notes INT-01 to INT-05, participation table, compliments and predictions, lesson learned | 2 |
| `evidence/evidence_log.md` | E, A, and Q evidence log | 3 |
| `backlog/backlog.md` | Stories S-1 to S-19, evidence trace, INVEST, AC-1 to AC-37, ranking and cut line | 4 |
| `docs/design/` | Design docs `S-1.md`, `S-3.md`, `S-4.md`, `S-6.md`, `S-7.md`, `S-8.md`, `S-2.md`, `S-5.md`, `S-9.md`, `S-11.md`, `S-10.md`, `S-12.md`, `S-13.md`, `S-14.md`, `S-17.md`, `S-19.md` (workflow monitor and agent health), `portal.md` (web pages), `login-limit.md` (sign-in limit); gap-check replies and adjudication (S-1 to S-14, S-17, AG-1 to AG-9, portal, login limit); `architecture.md` (stage-agent workflow), agent docs `AG-1.md` to `AG-9.md`, and `compliance-sources.md` (official GDPR sources) | 5 |
| `docs/plans/implementation_plan_v2.md` | Final implementation plan (agent workflow, UK/EU compliance, offices) | final |
| `docs/plans/S-1-plan.md` | Agent-written build plan for S-1 | 6c |
| `src/jobsboard/` | Application code; `db/` holds the PostgreSQL models, stores and Alembic migrations; `web/` the portal (routes, templates, stylesheet) | 6d |
| `demo.sh`, `scripts/` | One-command demo: starts the system in Docker, seeds demo accounts, runs a narrated walkthrough | final |
| `compose.yaml`, `Dockerfile`, `docker/` | The system in Docker: PostgreSQL, ClamAV, migrate, app and worker | final |
| `.github/`, `ruff.toml`, `.trivyignore` | CI: lint, tests and Trivy security checks | final |
| `scanresults.md`, `acceptedrisk.md` | CI scan results after each merge; vulnerabilities with no fix and their approval | final |
| `tests/` | Acceptance tests (AC ID in each test name) | 6b |
| `traceability/traceability.csv` | Evidence → story → AC → test | 7 |
| `LEDGER.md`, `prompts/` | Provenance ledger and every prompt it references | 8 |
| `report/REPORT.md` | Source for the submitted PDF | all |
| `AGENTS.md` | Standing instructions for the AI coding tool | 6a |
