#!/usr/bin/env bash
# Mutation testing of the S-1 and S-3 backend logic (handout 6c). Config: setup.cfg [mutmut].
# Needs the test database (docker compose up -d db) and the dev dependencies (make install).
# Writes evidence/final/mutation-backend.txt: every mutant's status, the counts and the score.
set -euo pipefail
cd "$(dirname "$0")/.."
MUTMUT="${MUTMUT:-.venv/bin/mutmut}"
OUT="${OUT:-evidence/final/mutation-backend.txt}"
rm -rf mutants
"$MUTMUT" run >/dev/null 2>&1 || true
RESULTS="$("$MUTMUT" results --all true 2>/dev/null)"
killed=$(grep -c ': killed$' <<<"$RESULTS" || true)
total=$(grep -cE ': (killed|survived|timeout|suspicious|no tests|segfault|skipped)$' <<<"$RESULTS" || true)
tested=$(grep -cE ': (killed|survived|timeout|suspicious|segfault)$' <<<"$RESULTS" || true)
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
