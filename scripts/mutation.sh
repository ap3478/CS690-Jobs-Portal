#!/usr/bin/env bash
# Mutation testing of the S-1 and S-3 backend logic (handout 6c). Config: setup.cfg [mutmut].
# Needs the test database (docker compose up -d db) and the dev dependencies (make install).
# Writes evidence/final/mutation-backend.txt: every mutant's status, the counts and the score.
set -euo pipefail
cd "$(dirname "$0")/.."
MUTMUT="${MUTMUT:-.venv/bin/mutmut}"
OUT="${OUT:-evidence/final/mutation-backend.txt}"
LOG="${LOG:-mutants-run.log}"
# mutmut runs the tests inside a copy of the project (mutants/) that has no .env, so the root
# conftest.py cannot find JOBSBOARD_TEST_DATABASE_URL there. Export .env's settings instead.
if [[ -f .env ]]; then
  set -a; source .env; set +a
fi
if [[ -z "${JOBSBOARD_TEST_DATABASE_URL:-}" ]]; then
  echo "mutation.sh: JOBSBOARD_TEST_DATABASE_URL is not set. Run make install (it creates .env)," >&2
  echo "then start the database with docker compose up -d db." >&2
  exit 1
fi
rm -rf mutants
# mutmut's exit code is not a pass/fail signal here (it is non-zero when mutants survive), so
# keep its output and check below that mutants were actually tested.
"$MUTMUT" run >"$LOG" 2>&1 || true
RESULTS="$("$MUTMUT" results --all true 2>/dev/null)"
killed=$(grep -c ': killed$' <<<"$RESULTS" || true)
total=$(grep -cE ': (killed|survived|timeout|suspicious|no tests|segfault|skipped)$' <<<"$RESULTS" || true)
tested=$(grep -cE ': (killed|survived|timeout|suspicious|segfault)$' <<<"$RESULTS" || true)
if [[ "$tested" -eq 0 ]]; then
  echo "mutation.sh: mutmut tested no mutants, so $OUT was not written." >&2
  echo "mutmut usually hides pytest's own error. Run the tests it uses to see it:" >&2
  echo "  PYTHONPATH=src .venv/bin/python -m pytest -x -q tests/test_s1_pipeline.py tests/test_s3_ranking.py" >&2
  echo "End of $LOG:" >&2
  tail -n 3 "$LOG" >&2
  exit 1
fi
{
  echo "mutmut $("$MUTMUT" --version 2>/dev/null | awk '{print $NF}') on src/jobsboard/pipeline.py and src/jobsboard/ranking.py"
  echo "commit: $(git rev-parse --short HEAD)   date: $(date -u +%Y-%m-%dT%H:%MZ)"
  echo "tests: $(awk '/^tests_dir/{f=1;next} /=/{f=0} f' setup.cfg | xargs)"
  echo
  echo "status counts:"
  awk '{print $NF}' <<<"$RESULTS" | sort | uniq -c
  echo
  echo "mutation score = killed / tested = ${killed} / ${tested} = $(python3 -c "print(f'{100*${killed}/${tested}:.1f}%')")   (all mutants: ${total})"
  echo
  echo "every mutant:"
  echo "$RESULTS"
  echo
  echo "survivors in full:"
  for m in $(grep ': survived$' <<<"$RESULTS" | sed 's/: survived$//'); do
    echo "--- $m"
    "$MUTMUT" show "$m" 2>/dev/null | grep -E '^[-+][^-+]' || true
  done
} > "$OUT"
cat "$OUT" | sed -n '1,12p'
