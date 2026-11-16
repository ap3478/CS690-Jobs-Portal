# Gap check adjudication: AG-4 (Warden)

Each question from `AG-4-gap-check-reply.md` is marked **Real gap** (then decided in `AG-4.md`) or **Answered**. Section references are to the revised `AG-4.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-15, for review by Aditya Pothuri. Decisions taken by Aditya in the session are marked **(Aditya)**.

| # | Verdict | Resolution in AG-4.md |
| --- | --- | --- |
| 1 | Real gap | §9: after S-17; AC-24 first, then AC-25. |
| 2 | Real gap | §9: both written now in this design step and skipped. |
| 3 | Real gap | §9: the build writes them in `tests/agents/test_ag4_compliance.py`; S-17's unit tests hold the EEA table. |
| 4 | Real gap | D10: R5 in scope; Aditya decides any cut. |
| 5 | Real gap | §4: `ComplianceInput`; S-17 adds the frozen columns; `postings.closed_at` exists. |
| 6 | Real gap | §2 and §4 Built on: the agent contract; fourth step, after Scribe. |
| 7 | Real gap | §4: an Enum (S-17); `Profile` dataclass with per-rule action and source IDs. |
| 8 | Real gap | §4: keyed by version; old versions kept. |
| 9 | Real gap | §4: the frozen value; never `resolve()` again. |
| 10 | Real gap | §5: a migration adds them. |
| 11 | Real gap | §5: same values for every document; findings are per document. |
| 12 | Answered | S-17 §4: country strings. |
| 13 | Real gap | S-17 §3: no external candidates. |
| 14 | Answered | S-17 §4: missing → EU on either side, then the stricter or the posting's. |
| 15 | Real gap | S-17 D3 covers every case. |
| 16 | Real gap | S-17 R2: frozen; not raised either. |
| 17 | Real gap | S-17 R2: the request that creates the application (no drafts). |
| 18 | Real gap | R2 and §5: on the application, by S-17, for every jurisdiction. |
| 19 | Real gap | R3: a run `reject`, not an application decision; consistent with R9. |
| 20 | Real gap | §2: the notice is S-17's; contents decided there (D5) **(Aditya)**. |
| 21 | Real gap | §2: S-17. |
| 22 | Real gap | §6.1: the applicant's display name; referees are a known gap. |
| 23 | Real gap | §6.1: UK, US and Irish formats; English only (A-6). |
| 24 | Real gap | §6.1: only labelled dates. |
| 25 | Real gap | §6.1: typed tokens; offsets not kept. |
| 26 | Real gap | R4: no findings, except date of birth (R6). |
| 27 | Real gap | §6.1: profile URLs redacted. |
| 28 | Real gap | §6.1: nine R5 kinds, three R6 kinds; actions `redacted` or `flagged`; `needs_review` is the run's status (D9), never a stage. |
| 29 | Real gap | D8 **(Aditya)**: every R5 kind holds for review; not only health. |
| 30 | Real gap | §6.1: the build writes them; Aditya reviews. |
| 31 | Real gap | §6.1: the whole line for R5, R6 and addresses; the match itself for other identifiers. |
| 32 | Real gap | §6.1: redacted and held; the recruiter decides on review. |
| 33 | Real gap | R6 and §6.1: photos are not in the text; labelled patterns for age and marital status. |
| 34 | Real gap | R6 and D8 **(Aditya)**: recorded only. |
| 35 | Real gap | §6.1: R4, then R6, then R5. |
| 36 | Real gap | §4: settings, 180 each **(Aditya, A-15)**. |
| 37 | Real gap | R7 and §5: `postings.closed_at`; S-6's close sets it later; postings never reopen; UTC date. |
| 38 | Real gap | §4: `LLM_PROVIDERS` with `uk_eu_approved`; none configured. |
| 39 | Real gap | R8: the flag alone; the contract and basis are checked outside the code. |
| 40 | Real gap | R8: false. |
| 41 | Real gap | R8: nothing else. |
| 42 | Real gap | §3: Scout's (AG-5). |
| 43 | Real gap | §5: replaced in one transaction. |
| 44 | Real gap | §5: kind and action only. |
| 45 | Real gap | §4 Built on: no domain exceptions or HTTP; only agent results. |
| 46 | Real gap | §9: IDs must exist in `compliance-sources.md`. |

Totals: 44 real gaps decided; 2 answered. Decisions by Aditya: A-15 (retention), A-16 (transfer basis), A-17 (review policy). Q-13 stays open with its default (no approved provider).
