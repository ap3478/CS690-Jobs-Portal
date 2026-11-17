#!/usr/bin/env bash
# One command to start the whole jobs board in Docker and watch it work: ./demo.sh
#
# 1. Checks .env has what the system needs (it never prints a value).
# 2. Starts everything (database, ClamAV, Mailpit, migrations, app, worker) and waits until ready.
# 3. Seeds the demo accounts (@example.com only).
# 4. Runs a narrated walkthrough against the running API (scripts/demo.py), in a throwaway container.
# 5. Leaves the system running and says where to look (the portal, the API, Mailpit) and how to stop.
#
# It never deletes data or volumes; each run adds new "Demo" postings.
set -euo pipefail
cd "$(dirname "$0")/.."

bold() { printf '\033[1m%s\033[0m\n' "$*"; }
fail() { printf 'demo: %s\n' "$*" >&2; exit 1; }

command -v docker >/dev/null || fail "Docker is not installed or not on PATH."
docker info >/dev/null 2>&1 || fail "Docker is not running. Start Docker Desktop and try again."
[ -f .env ] || fail "No .env file. Run: cp .env.example .env, then fill it in (see README: Install)."

missing=()
for key in COMPOSE_DB_PASSWORD JOBSBOARD_SEED_PASSWORD ERASURE_HASH_KEY; do
  grep -Eq "^${key}=.+" .env || missing+=("$key")
done
[ ${#missing[@]} -eq 0 ] || fail "Set these in .env first: ${missing[*]} (see .env.example and the README)."
JOBSBOARD_SEED_PASSWORD="$(grep -E '^JOBSBOARD_SEED_PASSWORD=' .env | head -1 | cut -d= -f2-)"
export JOBSBOARD_SEED_PASSWORD

bold "Starting the jobs board in Docker (the first run builds the image and downloads virus signatures; allow a few minutes)"
docker compose up -d --build

printf 'Waiting for the app'
for _ in $(seq 1 120); do
  if curl -fsS -o /dev/null http://127.0.0.1:8000/openapi.json 2>/dev/null; then break; fi
  printf '.'; sleep 2
done
curl -fsS -o /dev/null http://127.0.0.1:8000/openapi.json || fail "the app did not start; see: docker compose logs app"
printf ' ready.\nWaiting for ClamAV'
clamd_id="$(docker compose ps -q clamd)"
for _ in $(seq 1 300); do
  [ "$(docker inspect -f '{{.State.Health.Status}}' "$clamd_id" 2>/dev/null)" = "healthy" ] && break
  printf '.'; sleep 2
done
[ "$(docker inspect -f '{{.State.Health.Status}}' "$clamd_id")" = "healthy" ] || fail "ClamAV is not ready; see: docker compose logs clamd"
printf ' ready.\n'

bold "Seeding the demo accounts"
docker compose run --rm --no-deps -T -e JOBSBOARD_SEED_PASSWORD app python -m jobsboard.seed

bold "Walkthrough"
docker compose run --rm --no-deps -T -v "$PWD/scripts:/scripts:ro" -e JOBSBOARD_SEED_PASSWORD \
  -e PYTHONPATH=/app/src app python /scripts/demo.py

cat <<'EOF'

Look around yourself:
  Portal:          http://localhost:8000/
                   Sign in with a demo account and the JOBSBOARD_SEED_PASSWORD from your .env:
                     recruiter.us@example.com   (postings, ranked list, review, stage moves)
                     applicant.us@example.com   (jobs, apply, upload, withdraw, erase)
                     applicant.uk@example.com   (UK rules: health details are held for review)
                     manager.us@example.com     (Hiring for, compare candidates)
                   The walkthrough's "Demo: Backend Engineer" posting is there to explore.
  API, clickable:  http://localhost:8000/docs
  Alert emails:    http://localhost:8025 (Mailpit)
Stop everything:   docker compose down        (data is kept in Docker volumes)
EOF
