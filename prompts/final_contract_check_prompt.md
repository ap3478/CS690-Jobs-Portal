# contract-checker subagent (2026-11-28)

Given to the `contract-checker` subagent (`.claude/agents/contract-checker.md`, read-only) by
Claude Code. Summary of the full prompt:

- Sources of truth: docs/backend-design.md §3 (E1-E7, error shape §3.1) and docs/openapi.json.
- Page: src/jobsboard/web/routes.py and its templates. Backend: src/jobsboard/api.py and
  src/jobsboard/auth/web.py.
- For every place the page calls one of E1-E7 (or does the same action another way), check method
  and path, request fields, response fields read, and status codes handled; then check each
  contract row against the backend route and docs/openapi.json.
- Verify each finding by reading the code, give file:line, and return the report in the agent
  file's format (findings table, then the calls that matched); say where unsure.
