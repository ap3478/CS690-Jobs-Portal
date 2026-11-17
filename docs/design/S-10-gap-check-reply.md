# Gap check reply: S-10 (Withdrawn recorded separately from Rejected)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given one file holding `prompts/gap_check_prompt.md` (verbatim, with an instruction to read no other file and use no other tool) and the full text of `S-10.md` as it stood before this check. Recorded verbatim. Verdicts are in `S-10-gap-adjudication.md`.

---

These are the questions I would have to guess at to build S-10 from this design doc alone. I have not answered them.

**Applicant endpoint `POST /applications/{application_id}/withdraw`**
1. When several errors apply at once, which one wins? For example, a non-applicant calling with an id that doesn't exist (403 or 404?), an applicant withdrawing someone else's application that is already final (404 or 409?), or an application that is being erased and is also final (404 or 409?).
2. What exact JSON body and error code go with the 403 for other roles? The doc gives codes for the 404 and 409 but not for the 403.
3. Does the 409 `invalid_transition` body include any extra fields, such as from/to stage, as S-1's does? If so, what is "to" here?
4. If the client sends a body anyway, is it ignored silently or rejected? Does Content-Type matter?
5. Does the 200 response contain exactly those four fields, or the full application as S-1 returns it?
6. What does "being erased" mean as a stored state (a flag, a status, a pending job)? Is a fully erased application also a 404 with the same body?

**Recruiter path and permissions**
7. Does "any recruiter" (R2) mean any recruiter in the system, or only one with rights to that posting, as S-1 enforces for other moves?
8. If an applicant calls `POST /applications/{id}/stage` with `to_stage: "Withdrawn"`, should it stay 403 as for other moves?

**Stage model and the rest of the system**
9. Where does `WITHDRAWN` go in the `Stage` enum's order? That order may set key and display order in the pipeline and in lists.
10. Is there, or should there be, one shared definition of "final" or "closed" stages? Every place that checks for Rejected (S-8 uploads, S-7 duplicate check, S-9, open counts, filters, stats) would then treat Withdrawn the same way. Which of those places must change, and which must not?
11. Does S-7 block a second application whatever the first one's stage is? R4 depends on that. If S-7 only blocks open applications, R4 does not hold.
12. Does S-11's comparison need any code change, or only a test?
13. Does any other endpoint or report list stages or count per stage and need Withdrawn added, beyond the pipeline and the S-2 labels?

**Pipeline**
14. Where does the `"Withdrawn"` key go in the pipeline response? Is it always present, as an empty list when no application is withdrawn?

**Applicant view and S-13**
15. Which S-13 fields count as "rejection fields" that must be `null` for Withdrawn?
16. If an application already has a `stage_before_rejection` value, is it cleared when the application is withdrawn, kept but hidden, or never possible?
17. Should `SqlApplicationStore.save` skip the S-13 recording only for Withdrawn, or also for any other move that is not Rejected?

**Notice (AG-8)**
18. Is `{title}` the posting title at the moment of withdrawal? What if the posting has been edited or closed?
19. "To the applicant only (never their manager, S-5)": do other `stage_changed` notices go to managers today? If they do, is Withdrawn a special case, or should general behaviour change?
20. Does a stage history or audit log exist that records who made each move or when? If so, what is written for a withdrawal, given there is no "withdrawn by" field?

**Migration 0018**
21. What should downgrade do with existing Withdrawn rows: fail, convert them to Rejected, or something else?
22. Is 0018 really the next revision (what is its `down_revision`)? Must it use batch mode for SQLite, given CHECK constraints there need a table rebuild?

**Concurrency**
23. Does the row lock exist today in `save`, or must it be added? What isolation level or locking method is expected (for example SELECT ... FOR UPDATE), and how is it tested?

**Tests**
24. For each rule test (R2–R7), which path should withdraw: the applicant endpoint, the recruiter endpoint, or both? And what setup is expected, for example a manager for the R6 notice check?
25. If an existing test compares the full set of stages, should I stop the build and wait for Aditya's approval, or carry on with everything else?
