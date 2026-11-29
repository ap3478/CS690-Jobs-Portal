# Fresh-clone check (handout 7)

**To be done by a team member who did not write the README** (Ketan Verma or Abraham Eapen;
Aditya Pothuri and Claude Code wrote the "Run it" section). Follow `README.md` word for word, on
your own laptop, in a new folder, and fill in every `TODO` below. Paste real terminal output,
trimmed only where it says so. If anything fails or you had to guess, write it down, fix it (or
ask whoever wrote that part to fix it), and list the fix with its commit SHA in the last table.

## Who, where, when
| Field | Value |
| --- | --- |
| Checked by | TODO (name) |
| Date and time | TODO |
| Machine and OS | TODO (e.g. MacBook Air M2, macOS 15.2) |
| `python3 --version` | TODO |
| `docker compose version` | TODO |
| `make --version` (first line) | TODO |
| Commit checked (`git rev-parse --short HEAD`) | TODO |

## Steps (copy each command exactly as the README gives it)

```bash
git clone https://github.com/ap3478/cs690-jobs-portal.git fresh-clone-check
cd fresh-clone-check
```

| # | README step | Command | Result (last lines of output) | OK? |
| --- | --- | --- | --- | --- |
| 1 | Install everything | `make install` | TODO | TODO |
| 2 | Start the whole system | `make up` | TODO | TODO |
| 3 | Load demo data | `make seed` | TODO | TODO |
| 4 | Run every test | `make test` | TODO: the final pytest line and the coverage TOTAL line | TODO |
| 5 | Try the story, steps 1 to 3 | (in the browser) | TODO: what you saw for S-3 (ranked list, flag) and S-1 (moves) | TODO |
| 6 | Try the story, step 4 (restart) | `make restart`, reload | TODO: was the data still there? | TODO |
| 7 | Stop | `make down` | TODO | TODO |

## Problems found and what was fixed
| # | What went wrong or was unclear | Fix | Commit SHA |
| --- | --- | --- | --- |
| 1 | TODO (or "None found") | | |

---

## Pre-check by Claude Code (not the required check)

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

