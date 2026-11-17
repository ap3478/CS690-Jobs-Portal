# Gap check reply: the portal

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given one file holding `prompts/gap_check_prompt.md`'s prompt (verbatim) and the full text of `portal.md` as it stood before this check, and told to read no other file and use no other tool. Recorded verbatim. Verdicts are in `portal-gap-adjudication.md`.

---

## Cross-references and ownership
1. §4.2 says a successful login goes to "the role's home (§4.5)", but §4.5 is about look and accessibility. Does it mean the home redirects in §4.4?
2. The build file list includes `architecture.md` §4.4 and the README. Where is `architecture.md`? If it is under `docs/design/`, who may edit it, given that AGENTS.md marks that folder as team-owned?
3. §9 says `tests/test_portal.py` is "written in the design step". Does it already exist? If not, who writes it, given that the agent must not touch `tests/`? Who approves removing the skips, and when?
4. Are `jinja2` and `python-multipart` really in `requirements.txt` now? If one is missing, what should I do?
5. `scripts/demo.sh` should "print the portal address". Which address and port, and where in the script's output?

## Reusing the API code
6. Endpoint functions take FastAPI `Depends` parameters. When I call one directly, how do I get the user, store, clock, storage and mailer objects (for example from `app.state` or a shared factory)?
7. Do the endpoints raise domain exceptions or `HTTPException`? If they raise `HTTPException`, how do I find the error code (§4.6) to choose the message?
8. Some errors are FastAPI request-validation errors, not domain errors: `no_file`, an unknown `to_stage`, and missing form fields. These would go to the API's JSON handler. How should the portal produce them so they render as HTML? Should I validate fields myself before calling the API code?
9. When a page and its API endpoint differ, which should the page follow? For example: the withdraw form appears only in "open stages", but `allowed_next` might say otherwise; the pipeline select might offer Withdrawn to a recruiter.

## Sign-in, logout and session
10. How does `next` get from `GET /login?next=…` to `POST /login`? The POST lists only `email`, `password` and `csrf_token`. If `next` goes in a hidden field or the form's action URL, that reflects query-string text into the page, which R5 forbids.
11. What does `GET /login` do for a user who is already signed in: show the form or redirect home?
12. Is the `jobsboard_csrf` cookie set fresh on every `GET /login`? If two login tabs are open, the second overwrites the first, so the first fails. Is that acceptable?
13. If the login CSRF cookie is missing, expired (after 1 hour) or doesn't match, does the user get the 403 "Not allowed" page, or the login form again with a message? What text?
14. Logout redirects to `/login`, yet §4.6 defines `done=signed_out`. Should logout redirect to `/login?done=signed_out`?
15. What does `POST /logout` do with an expired session or a bad CSRF token?
16. If the email or password is empty or malformed on login, do I return 401 `invalid_credentials` or a 422 validation error?
17. When a cookie is present but invalid or expired, should the portal clear it on the redirect to `/login`?
18. Is there any limit on login attempts? Or is it exactly what the API does today (and what is that)?
19. What exactly is the HMAC key for CSRF: the raw cookie value? If the store keeps only a hash of the token, which value do I use, and how does a handler reach it?

## Request handling order and edge responses
20. In what order are checks applied: session, then CSRF, then role, then existence? For example, an applicant posting with a bad token to a recruiter URL, or an applicant opening `/recruiter/applications/999`: 403 or 404?
21. When a POST arrives with an expired session, what is "the page" for `next`? Is there a fixed mapping from each POST path to its page (for example stage move with `back=posting` goes to which posting)?
22. Unknown paths under portal prefixes (`/jobs/abc/xyz`, `/my/foo`) and the 405 for `GET /logout`: should these render HTML pages or Starlette's default JSON? How do I tell portal paths from API paths for unmatched routes?
23. Do the §4.3 headers, especially `Cache-Control: no-store`, also apply to `/static/portal.css`, 404/405 responses and redirects?
24. Which page form could ever return 401 (§4.3 lists it)? On a non-login page, should an auth failure redirect instead?
25. For "any other error", does that include unexpected exceptions (500)? What status do they get, and should anything be logged?
26. If a valid `done` code shows up on an unrelated page (for example `done=applied` on `/jobs`), show it or ignore it?
27. Should the error message appear above the form that failed when one page has several forms (the posting page has stage moves, hiring manager and close)?
28. How large can uploads be (the S-8 limit)? Is the size checked before the CSRF field in a multipart body is read? Does the server or middleware reject large bodies before the handler can render the HTML 413?

## Pages for everyone
29. `/jobs` shows only open postings. Can an applicant open `/jobs/{id}` for a closed posting? If so, what does it show in place of the apply form?
30. `get_posting` hides the hiring manager from non-recruiters. How does the page tell that the viewer is the assigned manager, so it can show the comparison link? Should I read the domain object directly?
31. What if no current privacy notice exists for this posting or jurisdiction? Hide the apply form, show an error, or something else?
32. What format is the notice text (plain text, Markdown or HTML)? Should line breaks or paragraphs be kept?
33. Whose jurisdiction picks the notice: the applicant's or the posting's?
34. Both cases of `notice_not_acknowledged` (box not ticked, notice changed) use the same error code and message. Should "the notice changed" get a different sentence?
35. "If they have applied": does this include withdrawn or rejected applications? Can a withdrawn applicant apply again? What does it show when the application is being erased (its link would 404)?
36. The "You applied on {date}" text and the "applied date" column: date only, or the full `YYYY-MM-DD HH:MM UTC`?
37. Notifications: is there a read or unread state, and does opening the page mark them read? Any limit on how many are shown?
38. What is the product name in the header? What is the label for each role ("Applicant", "Recruiter", "Hiring manager")?
39. What should show if a user's `display_name` is empty or null?

## Applicant pages
40. What are the field names and values for each confirm checkbox (withdraw, erase, close, apply)? For example `confirm=yes` versus `notice_acknowledged=on`.
41. How does each underlying document status map to "Processing", "Ready", "Refused" and "Failed"? Are there other statuses, and how should they show?
42. How is "which one is current" defined (S-8), and how should it be shown?
43. How should file size be formatted (bytes, KB or MB)?
44. Should the upload form still show once `too_many_documents` is reached? Should the size and count limits appear on the page?
45. Does the `accept` list (`.pdf,.docx,.png,.jpg,.jpeg`) match S-8's allowed types exactly?
46. Is a file input with a name but 0 bytes `no_file`, or an upload of an empty file?
47. Should the erasure form show for every status, including Withdrawn and Rejected?
48. Is Offer withdrawable in the API (`allowed_next`)? The doc lists it as an open stage.
49. For `invalid_transition` on withdraw, what are {from} and {to}? Stage enum values or S-2 labels?

## Recruiter pages
50. Does `/recruiter` list all open postings, or only this recruiter's? How can recruiters reach closed postings?
51. Stage counts on `/recruiter`: which stages are included (Rejected and Withdrawn too?), and how are they laid out?
52. Where do the Level options (values and labels) and the "seeded offices" for the selects come from? Is there an existing function to list offices? The doc says `postings_managed_by` is the only new query.
53. Skills: should duplicates, case and surrounding whitespace be normalised? What about a skill that itself contains a comma?
54. Can `invalid_posting` report more than one field at once?
55. Ranked list: which applications are included (withdrawn, rejected, erased)? How are ties ordered? How should fit scores be formatted (decimals or percent)?
56. Is "Not scored yet" also used for applications whose resume was refused or failed? Or is there a different marker?
57. Pipeline: should empty stage sections be shown? Should the recruiter's select include Withdrawn, which is an applicant action?
58. Unknown `to_stage` (422) has no code in §4.6. Which message does it get: the generic one?
59. If `back` is missing or invalid, where does the stage move redirect? Which page is re-rendered on an error?
60. What are the error codes and statuses for the hiring manager and close posts: closing an already-closed posting, an unknown manager email, a user without the manager role? Does the API allow clearing the hiring manager?
61. On a closed posting, which posting-page sections and forms are still shown (stage moves, hiring manager)?
62. Application page "jurisdiction": the applicant's or the posting's, and from which field?
63. Does "clean document" for the Download link mean status Ready? Anything else?
64. Workflow: what are `runs_for_subjects`' subjects (the application plus all its documents?) and their order? What are the run and step status values, and how are they displayed?
65. How is a step attempt's "reviewer" shown: display name, email or id?
66. Do Approve and Refuse need a reason field or confirm checkbox? Does the API accept a reason?
67. In `run_not_paused`, is {status} the raw enum value or a label?
68. If a run's subject document belongs to an application that is being erased, is that a 404 for approve and refuse?
69. Is the stage form on the application page the same as the pipeline's, with `back=application`?

## Hiring manager pages
70. "Newest first": by which timestamp (created or published)? Is it newest-first inside both the open and the closed groups?
71. What is the return type of `postings_managed_by`? What is `session` (a DB session like the other `db/postings.py` functions)?
72. What is the exact plural wording: "1 candidate not shown" and "2 candidates not shown"?
73. What does a non-assigned manager or an applicant get on `/manager/postings/{id}/compare`: 403 or 404 (whatever the API gives — and what is that)?
74. Does the comparison show only candidates at certain stages (for example Interview), purely as S-11 returns them?

## Look and testing
75. At 320 px, how should wide tables (ranked list, workflow steps) avoid horizontal scrolling: a scroll container, stacked rows, or something else?
76. Are stored times UTC-aware or naive? How should naive ones be treated when formatting as UTC?
77. In UI-4, how does "the run then finishes" happen in a test: a synchronous runner, a test helper, or a background worker?
78. In UI-12, what exactly is the S-2 notice text the test expects?
