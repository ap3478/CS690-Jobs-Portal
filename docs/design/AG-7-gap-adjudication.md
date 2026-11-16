# Gap check adjudication: AG-7 (Narrator)

Each question from `AG-7-gap-check-reply.md` is marked **Real gap** (then decided in `AG-7.md`) or **Answered**. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. S-12 D1 to D4 were decided by Aditya before the check; no question needed a new decision from him.

| # | Verdict | Resolution in AG-7.md |
| --- | --- | --- |
| 1 | Real gap | §4 Built on: the agent contract. |
| 2 | Real gap | §4: the run's subject, for logs. |
| 3 | Real gap | §4 Built on and §9: written in this task. |
| 4 | Real gap | §4 and R5: the step output; checked against the stored row under a lock. |
| 5 | Real gap | §4 Built on: read in the agent's transaction; null counts as false. |
| 6 | Real gap | §4 Built on and R5: by `application_id`; none → write nothing. |
| 7 | Real gap | R6 and §4 Built on: not caught; a failed attempt. |
| 8 | Real gap | §5: Alembic `0015`; two CHECKs. |
| 9 | Real gap | §5 and §9: yes; files listed. |
| 10 | Real gap | R2: `n` defined. |
| 11 | Real gap | R2: one space. |
| 12 | Real gap | R2: always "skills". |
| 13 | Real gap | R2: `a, b and 3 more`. |
| 14 | Real gap | R2: by skills shown; tie order. |
| 15 | Real gap | R2: skills shown only. |
| 16 | Real gap | R2: `and 1 more` allowed; one fewer each pass, so it ends. |
| 17 | Real gap | R2: drop the preferred sentence, then keep the first words. |
| 18 | Real gap | §4: at least 1, else `ValueError`. |
| 19 | Real gap | R2: S-6 refuses empty skills and repeats; punctuation kept. |
| 20 | Real gap | §4: posting order and case. |
| 21 | Real gap | §4: constants; content, not wording, is tested. |
| 22 | Real gap | §4 Built on and R3: `.text`, stripped; empty fails. |
| 23 | Real gap | R3: whole-word (S-4's test). |
| 24 | Real gap | R3: `n <= 4`. |
| 25 | Real gap | R3: "if any" on each side. |
| 26 | Real gap | R3: passes; preferred not checked. |
| 27 | Real gap | §4 Built on: none in the adapter. |
| 28 | Real gap | R5: an existing explanation is returned unchanged. |
| 29 | Real gap | §6 order: R4 first. |
| 30 | Real gap | R6. |
| 31 | Real gap | §4: a constant in `settings.py`. |
| 32 | Real gap | S-12 §4 and R1. |
| 33 | Answered | S-12 §8; D1 (template plus LLM), D3 (where shown) and D4 (a step) shape §2, §4 and R3. |
| 34 | Real gap | §9: with Aditya's approval. |
| 35 | Real gap | §9: the design only; the build after Aditya approves its plan. |
| 36 | Answered | Pydantic is used by every agent; `ScriptedLLM` exists (`adapters/llm.py`); §4 restates it. |
