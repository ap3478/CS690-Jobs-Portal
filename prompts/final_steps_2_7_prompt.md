# Final milestone, steps 2 to 7 (2026-11-28)

The request that started this work, in the Claude Code project thread. Aditya's reply was "yes"
to the plan below (written by the project's coordinating Claude session after an audit of the
repository against the final-milestone handout).

> The work is mostly docs, tests and release steps. The app itself doesn't need changes. In order:
>
> 1. **Ask your instructor** which two stories count (S-1 and S-3 look likely) and how to show
>    test-first work, since the backend is already built.
> 2. **Agent setup:** `CLAUDE.md`, `.claude/settings.json` deny rules, the three subagents, and
>    AGENTS.md additions.
> 3. **Design docs:** `docs/backend-design.md` with INV IDs, `docs/openapi.json`,
>    `docs/architecture.md` with a diagram image, and 2 ADRs.
> 4. **API tests:** put them in `tests/api/` with honest failing-first evidence, tag
>    `final-tests-locked`, and add `backend-plan.md`.
> 5. **More tests:** characterization tests, a contract-checker run, and a "Try the story"
>    section with screenshots taken after a restart.
> 6. **Test strength:** a coverage threshold, a Hypothesis property test, and a mutation run.
> 7. **README:** a "Run it" section with one command per step (a Makefile works) and a
>    fresh-clone check by a teammate who didn't write the code.
> 8. **Wrap-up:** fix ledger SHAs and the two "None" risks, then `FINAL.md`, the report, slides,
>    video, the `v1.0` tag and the release.
>
> Want me to start on steps 2–7 now?

Aditya: "yes"

Instructions passed with it: assume S-1 and S-3 until the instructor says otherwise; do not
fabricate test-first evidence (show red tests by running the new API tests against the commit
before each endpoint was added, and record that honestly); do not create the v1.0 tag or
release; leave step 8 for later; the fresh-clone check needs a teammate who did not write the
code, so only prepare it; add ledger entries citing commit SHAs; open a pull request for review.
