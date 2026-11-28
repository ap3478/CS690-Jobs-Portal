# One command per action (README: Run it). Needs Python 3.11+, Docker with Compose, and make.
# On Windows without make, run the command after each target's name by hand (Git Bash or WSL).

PY      ?= python3
VENV    := .venv
BIN     := $(VENV)/bin
PYTHON  := $(BIN)/python
export PYTHONPATH := src

.PHONY: install up down restart seed demo test test-api coverage property mutation lock-check openapi

## install: virtual environment, pinned dependencies, and .env from .env.example (with a fresh erasure key)
install:
	$(PY) -m venv $(VENV)
	$(PYTHON) -m pip install --quiet --upgrade pip
	$(PYTHON) -m pip install --quiet -r requirements.txt
	$(PYTHON) scripts/make_env.py

## up: start the whole system in Docker (database, ClamAV, Mailpit, migrations, the API and portal, worker)
up:
	docker compose up -d --build
	$(PY) scripts/wait_for.py http http://127.0.0.1:8000/openapi.json 600

## down: stop everything; data stays in the Docker volumes
down:
	docker compose down

## restart: stop and start the API, portal and worker again (the database keeps its data)
restart:
	docker compose restart app worker
	$(PY) scripts/wait_for.py http http://127.0.0.1:8000/openapi.json 120

## seed: load the demo company, offices and accounts into the development database (safe to re-run)
seed:
	$(PYTHON) -m jobsboard.seed

## demo: start everything, seed, and run the narrated walkthrough against the live API
demo:
	./demo.sh

## test: every test (unit, acceptance, API, characterization, property) with the 80% coverage gate
test:
	docker compose up -d db
	$(PY) scripts/wait_for.py tcp 127.0.0.1 5433 120
	$(PYTHON) -m pytest -q --cov --cov-report=term:skip-covered
	$(PYTHON) -m coverage report --include='src/jobsboard/web/*' --fail-under=80 >/dev/null

## test-api: only the locked API acceptance tests (tests/api/)
test-api:
	$(PYTHON) -m pytest -q tests/api

## coverage: the backend and portal coverage reports saved in evidence/final/
coverage:
	$(PYTHON) -m pytest -q --cov --cov-report= >/dev/null
	$(PYTHON) -m coverage report --omit='src/jobsboard/web/*' --fail-under=80 | tee evidence/final/coverage-backend.txt
	$(PYTHON) -m coverage report --include='src/jobsboard/web/*' --fail-under=80 | tee evidence/final/coverage-frontend.txt

## property: the Hypothesis property test only
property:
	$(PYTHON) -m pytest -q tests/property

## mutation: mutmut on the S-1 and S-3 backend logic (config in setup.cfg); results in evidence/final/
mutation:
	scripts/mutation.sh

## lock-check: the locked tests have not changed since the tag (prints nothing when they hold)
lock-check:
	git diff --stat final-tests-locked HEAD -- tests/api tests/test_s1_pipeline.py tests/test_s3_ranking.py

## openapi: regenerate docs/openapi.json from the running code
openapi:
	$(PYTHON) scripts/export_openapi.py
