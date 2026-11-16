# Gap check reply: AG-8 (Herald), revised for stage_changed

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `AG-8.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-8-stage-changed-gap-adjudication.md`.

---

These are the questions I would have to guess at to build AG-8 from this doc as written. Most are about `stage_changed`, the only part not built yet. I have not answered any of them.

**Scope and files**
1. Is the `stage_changed` build one task with S-2, with S-13, or on its own? Which check ends it: AC-5, AC-19, Herald's `stage_changed` contract tests, or all three?
2. §9 lists build files for S-5 only. Which files may I change for `stage_changed`? Is `SqlApplicationStore`'s module one of them? Is the settings module one, if `APPLICANT_STAGE_LABELS` doesn't exist yet? Is migration `0016` one?
3. Is migration `0016` mine to write, or does it already exist? Does `0015` exist, and what is it? Does `0016` also change a CHECK on `notifications.kind`? (§5 doesn't say whether that column has one.)
4. Do Herald's `stage_changed` contract tests already exist in `tests/agents/test_ag8_notification.py` with skip markers? Or is someone still to write them? Who approves removing the skips?
5. Does `settings.APPLICANT_STAGE_LABELS` already exist? What are its keys (Stage enum members, enum values or names) and its exact label values? A-19 and A-20 are cited but not included in the doc.

**Emitting from `SqlApplicationStore.save`**
6. How do I tell "the stage changed": compare against the stored row before the update, or against something the domain object carries?
7. Is the first save, when the application is created by apply, a "stage change"? If save is called from the apply path, does the applicant get `stage_changed` as well as `applied`?
8. "Every move": does that include backward moves, moves out of Rejected (reopening), and a save to the same stage? Does it include moves made by the system or by the applicant (for example a withdrawal, if that is a stage)?
9. Does `save` have the session and transaction to pass to `emit`? Can it read the posting's title and the recruiter's details there, or do I add those reads?
10. What `now` do I pass to `start_in`? Does "visible at once" (A-20) mean anything more than queuing the run immediately?
11. If a bulk move or several fast moves happen, is per-event ordering acceptable when retries can reorder notifications? Can two saves run concurrently, and if they do, is a duplicate or a missing event acceptable?

**Event data**
12. `stage`: is it the enum name, the enum value, or something else? Herald must recognise "Rejected" from it. What exact string or value means Rejected?
13. `label`: what if the stage has no entry in `APPLICANT_STAGE_LABELS`? For Rejected, is `label` still stored, and as what (the configured label, or "Not progressing")?
14. `last_label`: what does "last" mean? The label of the stage just before Rejected, or the furthest stage reached? What if that earlier stage has no label? Exactly when is it null?
15. `emit` takes `data: dict[str, str]`, but `last_label` can be null. Should it be a missing key, an empty string, or a `None` value? If `None`, does the signature change?
16. `contact_name` and `contact_email`: is "the posting's recruiter" `postings.created_by`, or some other assigned recruiter? Which user columns hold the name and email? What if the name is empty?
17. Should `emit` check that the required data keys are present for each kind, or only check the kind?

**Herald and text**
18. Should Herald check the `stage_changed` data keys when it runs? What does it do if a key is missing: fail the attempt, fall back, or write nothing?
19. Is the Rejected test exactly "`stage` equals the Rejected value", even if `label` happens to differ?
20. If a label already ends in punctuation, is the template still applied literally (which could give a doubled period)?
21. Does `GET /me/notifications` need anything new for `stage_changed`, such as `kind` or `stage` in the response? Or is it unchanged?

**Carried over from S-5 (confirming, not new)**
22. If the posting's recruiter is the applicant's manager, the rejection notice still names that manager as the contact. Is that intended, given the "never tell the manager" rule (R2 covers recipients only, not the text)?
23. Is the same single INFO log line (event id and count) wanted when `stage_changed` ends with no recipients?
