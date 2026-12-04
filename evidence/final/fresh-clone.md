# Fresh-clone check (handout 7)

Done by **Abraham Eapen**, who did not write the "Run it" section (Aditya Pothuri and Claude Code
wrote it). He cloned the repository into a new folder on his own laptop and followed `README.md`
as it stood at `main` (`b8f82af`). Claude Code (in the same VS Code window) gave him the steps in
README order, then read the recording and wrote this file from it; every command was typed by
Abraham in his own terminal.

**The full terminal recording** of the command-line part, made with `script`, is
[`fresh-clone-terminal.log`](fresh-clone-terminal.log), unedited (1.6 MB, mostly progress-bar
redraws). The excerpts below are copied from it with only terminal control codes, spinner frames
and repeated redraws removed; no output line was changed.

## Who, where, when
| Field | Value |
| --- | --- |
| Checked by | Abraham Eapen |
| Date and time | 2026-12-04, 16:56 to 17:06 EST (terminal), 17:13 to 17:42 EST (browser and restart) |
| Machine and OS | Windows laptop, WSL2 Ubuntu 24.04.1 LTS, Docker Desktop (engine 29.8.0) |
| `python3 --version` | Python 3.12.3 |
| `docker compose version` | Docker Compose version v5.5.1 |
| `make --version` (first line) | GNU Make 4.3 (installed just before the check: it was missing; see problem 1) |
| `git --version` | git version 2.43.0 |
| Commit checked (`git rev-parse --short HEAD`) | `b8f82af` |
| Browser | Windows browser at <http://localhost:8000/> |

## Steps

```text
$ git clone git@github.com:ap3478/CS690-Jobs-Portal.git fresh-clone-check
Cloning into 'fresh-clone-check'...
Receiving objects: 100% (1771/1771), 2.29 MiB | 7.46 MiB/s, done.
Resolving deltas: 100% (1033/1033), done.
$ cd fresh-clone-check
$ git rev-parse --short HEAD
b8f82af
```

| # | README step | Command | Result (from the recording) | OK? |
| --- | --- | --- | --- | --- |
| 1 | Install everything | `make install` | `.env created from .env.example with a new ERASURE_HASH_KEY. ...` | Yes |
| 2 | Start the whole system | `make up` | `Error pull access denied for jobsboard, repository does not exist or may require 'docker login'` (16 redraws of one line, see problem 3), then `Image jobsboard:dev Built 96.4s`, volumes and network created, `Container jobsboard-clamd-1 Healthy`, `Container jobsboard-mailpit-1 Started`, and `ready: http://127.0.0.1:8000/openapi.json`. Afterwards `docker compose ps`: app (healthy), worker, db (healthy), clamd (healthy), mailpit (healthy). | Yes |
| 3 | Load demo data | `make seed` | `offices created: 3, users created: 6, users updated: 0` | Yes |
| 4 | Run every test | `make test` | `1 failed, 703 passed, 5 skipped, 1 warning in 247.16s (0:04:07)`; `Required test coverage of 80.0% reached. Total coverage: 93.64%`; `make: *** [Makefile:45: test] Error 1`. The failure was `test_attempts_while_locked_do_not_extend_it`, `assert 902 <= 901` (problem 4). The 5 skips: `OCR: tesseract is not installed` (the tests run on the host, and tesseract is only in the Docker image). | **No**, 1 flaky failure |
| 5 | Try the story, steps 1 to 3 | (in the browser) | As `recruiter.us`, created "Market data engineer" (Senior, New York, required Java and kdb+, preferred SQL). As `applicant.us` (Alex) and `applicant.uk` (Sam), acknowledged the notice, applied and uploaded a DOCX resume (Alex: Java, kdb+, SQL; Sam: Java, SQL). The ranked list showed Alex 1st, fit 100, no flag; Sam 2nd, fit 65, **Does not meet minimum**, missing **kdb+**, both still under Applied (AC-6, AC-8; `screens/s3-flag-before-reject.png`). Moved Alex Applied → Screened (AC-1) and Sam Applied → Rejected. | Yes |
| 6 | Try the story, step 4 (restart) | `make restart`, reload | After the restart (app container up since about 17:26) and a reload: pipeline Screened 1 (Alex), Rejected 1 (Sam), Applied 0; ranked list shows only Alex (Sam left it when Rejected, INV-14); Alex's **My applications** shows "Under review" (the applicant label for Screened); Sam's shows "Not progressing", "You reached: Received" and a feedback contact. Screens: `screens/*-after-restart.png`. The data was still there. | Yes |
| 7 | Stop | `make down` | All `jobsboard` containers stopped; the volumes `jobsboard_pgdata`, `jobsboard_storage` and `jobsboard_clamav-db` kept (checked with `docker ps` and `docker volume ls`). | Yes |

Steps 5 to 7 and the `make` install were done outside the `script` recording: the browser steps
are shown by the screenshots, and `make restart` and `make down` by the container uptimes and
`docker ps` afterwards.

## Problems found and what was fixed
| # | What went wrong or was unclear | Fix | Commit SHA |
| --- | --- | --- | --- |
| 1 | `make` was not installed on Ubuntu 24.04 in WSL, although the README said "macOS and Linux have it". Abraham ran `sudo apt install -y make` first. | README prerequisites now say make may be missing on Ubuntu and WSL, with the install command. | `8d4f98b` |
| 2 | The README had no clone command; Abraham had to know the URL and that the private repository needs SSH (or a token). | README "Run it" now starts with the clone command (SSH and HTTPS) and says the repository is private. | `8d4f98b` |
| 3 | `make up` printed `Error pull access denied for jobsboard ...` before building; it looks like a failure but is not (Compose tries to pull the local image name first, then builds it). | README note that the line is harmless. `pull_policy: build` in `compose.yaml` was considered and not done, to leave CI's compose behaviour alone. | `8d4f98b` |
| 4 | `make test` had 1 failure: `tests/test_login_limit.py::test_attempts_while_locked_do_not_extend_it`, `assert 902 <= 901`. Re-run alone 20 times on the same machine right after: **20 passed**. The lock is `locked_until = now + 15 min` and the answer is `ceil(locked_until - now)` (`src/jobsboard/auth/service.py:80`, :88), both from the app's wall clock, so a value above 900 means the clock stepped backwards during the full run, which WSL2's clock can do when it re-syncs with Windows. Not a bug in the lock (R3 holds), but the test depends on a clock that only moves forward. | **Not changed** (Abraham's decision): changing a test's assertion needs the login-limit owner and the team; recorded as a known flaky test and a ledger risk. | none |
| 5 | Found before this check, in Claude Code's own working copy the same day: `pip install -r requirements.txt` resolved FastAPI's unpinned dependency `opentelemetry-api` to 1.46.0, and every API test then failed with `TypeError: get_logger() takes 1 positional argument ...`. Abraham's fresh clone got 1.46.1 and did not hit it, so the failure depended on the install day. | `opentelemetry-api==1.46.1` pinned in `requirements.txt`; full suite afterwards in the working copy: `739 passed, 6 skipped`, coverage 93.60%. | `6b2ab34` |

Fixes 1 to 3 and 5 are on branch `abraham/final-items` and were not re-checked from a second
fresh clone; do that once the branch is merged, before tagging v1.0.

---

## Appendix: earlier pre-check by Claude Code (2026-11-28, not the required check)

The text below was in this file before Abraham's check and is kept unchanged.

On 2026-11-28 Claude Code cloned the branch into a new folder in its cloud sandbox and ran the
steps it could. The sandbox has no Docker daemon, so `make up` and the Docker part of `make test`
could not run there; PostgreSQL 16 was started by hand on port 5433 instead. This only shows the
non-Docker commands work; it does not replace the check above.

Cloned with `git clone` into a new folder, branch `claude/project-thread-g47w5p`.

```text
$ make install
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt
.venv/bin/python scripts/make_env.py
.env created from .env.example with a new ERASURE_HASH_KEY. Change JOBSBOARD_SEED_PASSWORD and COMPOSE_DB_PASSWORD if you like.
$ .venv/bin/python -m pytest -q tests/api tests/characterization tests/property   (database started by hand: no Docker daemon in the sandbox, so `make test` could not start it)
.......................................................                  [100%]
55 passed in 39.93s
$ make seed   (against the hand-started database on 5433)
.venv/bin/python -m jobsboard.seed
offices created: 0, users created: 0, users updated: 0
$ make lock-check
git diff --stat final-tests-locked HEAD -- tests/api tests/test_s1_pipeline.py tests/test_s3_ranking.py
$ make up
failed to connect to the docker API at unix:///var/run/docker.sock; check if the path is correct and if the daemon is running: dial unix /var/run/docker.sock: connect: no such file or directory
make: *** [Makefile:21: up] Error 1
```

`make install` worked as written (Python 3.13). The tests and `make seed` worked against the hand-started database. `make lock-check` printed nothing (the locks held). `make up` failed only because there is no Docker daemon in the sandbox; it, `make test` and the browser steps are untested until the team member runs them.

