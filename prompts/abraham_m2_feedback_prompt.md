# Milestone 2 feedback fixes and Abraham's final-milestone items (Abraham Eapen, 2026-12-04)

Claude Code (Claude Opus 5.5, claude-opus-5-5), VS Code extension, WSL on Abraham's laptop.
Ledger entries 89 onward.

## Prompt, verbatim

> I am Abraham. Lets complete out the items for Abraham. However please read the instructors
> feedback regarding milestone2 : First, as your own ledger notes, the Edit deny rule does not stop
> a shell write such as sed -i into tests/acceptance/, so add a Bash rule or a hook. Second, a
> headless review that finds nothing tells you little, so have the reviewer list what it checked.

## Context the agent had

Earlier in the same session Abraham asked for a read-only review of the repository against
`CS690_Final_Milestone_Handout.docx`. That review listed the open items Abraham could take:
the fresh-clone check, the screens after a restart, a reviewer run with its report, answers to
the contract-check findings, and a review of the design docs he owns (AG-1, AG-2, AG-3, AG-9,
S-8, S-9; LEDGER entry 25).

In this repository the locked tests are `tests/api/`, `tests/test_s1_pipeline.py` and
`tests/test_s3_ranking.py` (there is no `tests/acceptance/`), so the fix covers those paths.
