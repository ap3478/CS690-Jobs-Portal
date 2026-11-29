# CLAUDE.md

Claude Code reads this file at the start of every session in this repository. The standing
rules for every AI coding tool live in `AGENTS.md`; this file imports them so there is one
source of truth.

@AGENTS.md

## Claude Code specifics

- Permission rules are in `.claude/settings.json`. They deny edits to the locked test folders
  (`tests/api/` and the Milestone 1 acceptance tests of S-1 and S-3) and reads of `.env`. Do not
  try to work around a denied tool call; stop and tell the team member.
- Subagents are in `.claude/agents/`: `test-writer`, `reviewer` and `contract-checker`. When a
  subagent does the work, its name goes in the ledger entry's `tool` field.
- Start in plan mode for any build task (AGENTS.md rule 1): show the plan and wait.
