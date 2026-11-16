# Gap check reply: S-2 (see my application's current stage)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `S-2.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `S-2-gap-adjudication.md`.

---

These are the questions I would have to guess at to build S-2 from this prompt and design doc alone. I have not answered them.

Scope and what this task covers
1. The doc says S-2 is "built together with S-13 and Herald's stage-change notices (AG-8)". Does this task cover only S-2 (the `status` label), or must I also build S-13's `last_stage_reached` / `feedback_contact` / `stage_before_rejection` and AG-8's notices?
2. Section 2 says "every stage move sends them an in-app notice". Is sending that notice part of S-2's build, or only AG-8's? If it is S-2's, what does the notice say, where is it stored, and how does the applicant read it?
3. The task prompt names no files. Which files may I change: settings, the API module, the domain module, the store?
4. The only check named is AC-5. Is that the whole stopping condition, or must other tests (S-7, S-1, S-9) still pass unchanged?

Stages and labels
5. Are S-1's stages exactly Applied, Screened, Interview, Offer and Rejected? If S-1 has any other stage (for example Hired, Withdrawn, Declined or a draft state), what label does it get?
6. If a stage has no entry in `APPLICANT_STAGE_LABELS`, what should happen: an error (KeyError or 500), a fallback label, or leaving the application out?
7. How is the stage represented: an Enum or a plain string? Should the label lookup use the enum's `.value`, its `.name`, or the enum member itself? Do the keys' exact spelling and case match S-1?
8. Can a new application have no stage set? Does it always start at "Applied"?
9. OQ-1 (offer declined) is open. If an application can already reach a state after Offer, what should the list show? (I must not invent this, but I need to know whether the case can occur.)

Settings
10. Does a `settings` module already exist, and at what import path? Should `APPLICANT_STAGE_LABELS` be a plain module constant, or something that can be overridden (env or config)?

Response shape of GET /me/applications
11. Does each entry already have a field named `status` (possibly the "Submitted" value from E-1)? If so, do I replace it or rename something?
12. Does the current response include the internal `stage` name, or any score, skill or explanation? Non-goal S-4 R7 says no internal stage names are shown. Must I remove those fields, even though that could break S-7 tests or the S-7 R5 contract?
13. Before S-13 is built, should `last_stage_reached` and `feedback_contact` be missing, null, or left out entirely?
14. Where does the string "Submitted" come from today? Is there code or a label I am expected to remove?
15. For "newest first", is newest by application creation time or by the last stage change? (This matters for an application moved several times in a day.)

R3 "same transaction" / at once
16. Is the label computed when the list is read (from the current stage), or stored and updated when the stage moves? Does the store have a real transaction mechanism that R3 refers to, or is "same transaction" satisfied by reading at request time?
17. Which endpoint or domain function is "the recruiter's move"? Does it already exist (from S-1)? Must S-2 change it, for example to send the notice in the same transaction?
18. Can stages move backward (for example Interview back to Screened), or out of Rejected? Does S-2 just show whatever the current stage is?

Callers and access
19. "Internal applicant": does the label apply only to internal applicants, or to every caller of `/me/applications`? How is an internal applicant identified?
20. How is the caller identified (auth header, test dependency override)? Is that already settled by S-7?

Erasure and edge cases
21. Is leaving out applications being erased (S-9 D6) already done by the existing endpoint, or must S-2 add it?
22. If one move fails partway, can the shown label and the notice disagree, and what should happen then?

Test
23. How does AC-5 set up an application at Interview: through the recruiter HTTP endpoint, a domain call, or direct store seeding? Which fixtures and helpers does it expect to exist?
24. Which exact field and value does AC-5 assert (`status == "Interviewing"`, plus no "Submitted" anywhere in the body)? Does it also assert that some fields are absent?
25. AC-5 is skipped until the build. Does "the build" mean I remove the skip marker? AGENTS.md says never to remove a skip marker to make code pass, so who un-skips it, and when?
