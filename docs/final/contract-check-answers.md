# Answers to the contract check (handout 5c)

Section for `FINAL.md` ("your answers to the contract check"). The findings are in
`evidence/final/contract-check.md`: the `contract-checker` subagent's report, run 2026-11-28 at
`8a7f18d` (LEDGER entry 87). Each finding was checked again against the code at `9050e22` and
decided by Abraham Eapen on 2026-12-05 (LEDGER entry 100). Every fix is on the contract side: the
code already did what the contract now says, so the contract changed alone, first (handout 4e),
and no code or test changed.

| # | Endpoint | Finding (short) | Answer | Where |
| --- | --- | --- | --- | --- |
| 1 | E1–E7 | `docs/openapi.json` lists no 401, 403, 404, 409 or 429 responses, though §3.3 said the fields were listed there | **Fixed** (contract): §3.3 now says the §3.2 and §3.4 tables are the contract and openapi.json is FastAPI's generated description, listing only its own 422 | `892f10f` |
| 2 | E1–E7 | openapi.json success bodies are untyped objects (no response models) | **Fixed** (contract): same §3.3 change; success fields are specified only in the tables, which `tests/api/` checks | `892f10f` |
| 3 | E4 | openapi.json shows no request body for apply | **Rejected**: deliberate; `apply_body` (`api.py:430`) reads the raw body so that no body at all is accepted (S-7 §4, S-17 §4), and §3.3 says so; behaviour matches E4 | — |
| 4 | E2 | The optional `hiring_manager_email` (S-11) and its 422 are not in E2 | **Fixed** (contract): E2's request body and 422 now list it | `892f10f` |
| 5 | E4 | E4's error bodies carry `posting_id`, not listed in the row | **Fixed** (contract): `posting_id` listed on 404, 422 `notice_not_acknowledged`, 409 `already_applied` and 409 `posting_closed` | `892f10f` |
| 6 | E4 | The code checks 404, then 422 notice, then 409s; the general order puts 422 before 404 | **Fixed** (contract): E4 gives its own order (S-7 R7, S-17 §4), and the general line says its 422 is request-model validation only | `892f10f` |
| 7 | E6 | The pipeline leaves out applications being erased; INV-5 says every application is in one list | **Fixed** (contract): E6 says erased applications are left out (S-9 D6), and INV-5 is qualified to match | `892f10f` |
| 8 | E3 | `controller`'s keys are not spelled out | **Fixed** (contract): E3 lists `{"legal_entity", "office_name", "contact_email"}` | `892f10f` |
| 9 | E5 (page) | For an unknown id with a bad stage, the page answers 404 where the API answers 422 | **Rejected**: the page's order (session, CSRF, role, existence 404, then the action's checks) is decided in `portal.md` §4.7 [20] and cited at `web/routes.py:4-5`; the JSON API keeps §3.2's order | — |
| 10 | E3, E6, E7 | openapi.json lists a 422 for GET routes, which cannot happen | **Rejected**: FastAPI adds a default 422 to every route; §3.3 now says openapi.json is not the source of error codes | — |
| 11 | E1 (page) | The page does not count an empty email or password toward the lockout; the API counts an empty email | **Rejected**: designed and written down in `login-limit.md` (lines 22 and 28 for the page, line 52 for the API); status and error code match E1 either way | — |

Totals: 7 fixed (all in the contract, one commit), 4 rejected with a reason. The checker was
unsure about 9 and 11, and said why: for 9 it had not read `portal.md`, and for 11 it had not
checked `auth/service.py`. Both turned out to follow decisions already in the design docs.
