# test-writer subagent: tests/api (2026-11-28)

Given to the `test-writer` subagent (`.claude/agents/test-writer.md`) by Claude Code. Summary of
the full prompt, which listed:

- Read AGENTS.md, docs/backend-design.md (E1-E7, §3.1, INV rules), docs/design/S-1.md,
  docs/design/S-3.md, backlog AC-1..AC-4 and AC-6..AC-8, the root conftest.py, and the existing
  S-1/S-3 tests (not to be modified). Do not use git.
- Write tests/api/conftest.py, test_s1_api.py, test_s3_api.py, test_error_codes.py.
- Call the API over HTTP with TestClient; import the app inside a fixture so a missing endpoint
  fails each test, not collection.
- Fixtures: api, recruiter, applicant_client, posting(required_skills), apply, scored. Scores
  are arranged with save_score straight in the test database, because no endpoint writes a score
  (S-4 D3); the ranked list is still read over HTTP. Extra applicants are created with add_user.
- One test per AC with the AC ID in the name, expected values from the AC wording and the
  contract (AC-2's exact 409 body; AC-6 scores 40/90 -> [A, B]; AC-7 55/80/70 -> B, C, A).
- One test per contract error code: 401, 403, 404, 409, 422, 429, each refused stage move also
  checking the pipeline is unchanged (INV-4); the 429 test on a fresh account.
- Run pytest on tests/api and ruff; fix a test only if its expected value contradicts the AC or
  contract, never to match the code; report the list of tests and where each expected value came
  from.
