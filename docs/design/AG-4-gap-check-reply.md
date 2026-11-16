# Gap check reply: AG-4 (Warden)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-15, given only `prompts/gap_check_prompt.md` and the full text of `AG-4.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-4-gap-adjudication.md`.

---

These are the questions I would have to guess at to build AG-4 from this doc alone. I have not answered them, and I did not open any files.

**Scope and process**
1. The status is "designed only; new scope". Am I cleared to build this now, and which single acceptance criterion comes first?
2. `tests/test_s16_compliance.py` is "not yet written". Who writes it, and do I wait for it? Is `tests/test_s17_offices.py` already written?
3. The table tests for the 30 EEA codes plus GB, and the "every rule names a source ID" test: which file do they go in, and who writes them?
4. D3 says R5 is cut first "if time runs short". Who makes that call, and is R5 in scope for this build?

**Interface and integration**
5. What do `ExtractedText` and the application object look like? Which fields already exist: `jurisdiction`, `compliance_profile_version`, `notice_ack_at`, applicant office, posting office, posting close date?
6. Is there an agent base class or protocol? What is the run method's signature, is it sync or async, and where does this agent sit in the pipeline (after extraction, before scoring)?
7. Is `Jurisdiction` an Enum or the `Literal["UK","EU","OTHER"]` shown? What is a `Profile`? How is a "profile rule" represented so it can carry a source ID?
8. What format does `compliance_profile_version` take, where does the current version live, and must old versions be kept so frozen applications still resolve?
9. Should the agent take `jurisdiction` from the frozen value on the application, or call `resolve()` again?
10. Do `documents.redacted_text`, the `compliance_findings` table, `applications.retention_until` and `applications.llm_allowed` already exist? If not, what schema, and how are migrations handled?
11. An application can have several documents, and each run writes the application's `retention_until` and `llm_allowed`. How are conflicts or overwrites resolved?

**R1: jurisdiction (S-17)**
12. Does `resolve()` take office IDs or country codes? If office IDs, where is the office-to-country mapping?
13. What is the "applicant's office" for an external candidate who is not an employee? Their country of residence? Missing?
14. Does "missing → EU" apply when the applicant's office is missing, the posting's, or either? If one is missing and the other is UK, the result is UK vs EU, which goes to "the posting's" office. What does that mean when the posting's office is the missing one?
15. Codes: ISO alpha-2 only? How should these be treated: lowercase input, "UK" instead of "GB", "EL" for Greece, GI/JE/GG/IM, and CH?
16. "Never lowered": if an applicant moves to a stricter office, is the value raised? Is EU to UK, or UK to EU, a change or a no-op? I don't have the text of AC-28 to AC-30.
17. When exactly is "apply time": draft creation or submit?

**R2: lawful basis**
18. Where is `lawful_basis` recorded? It is not in `ComplianceResult` or in §5 Data. What does "recorded" mean for OTHER?

**R3: privacy notice**
19. How is "reject, reason no_notice" expressed? `ComplianceResult` has no status or reason field. Is it an exception, a finding, or a document status? How does this square with R9, "never rejects an applicant"?
20. Am I building the notice text or page? It must state the retention period (OQ-1, open) and the transfer basis (OQ-4, open, "do not build anything that depends on this"). Who supplies the controller entity names and contact details per office?
21. Is the portal-side block on submit (AC-26) part of this task, or separate?

**R4: direct identifiers**
22. How should names be detected with regex and keywords only? From the applicant's known name on the application? Do they include other people's names, such as referees?
23. Which countries' phone, postal address and national ID formats are in scope (UK NINO, US SSN, Irish PPS, others)? Is the input English only?
24. How do I tell a date of birth from other dates when there is no "DOB" label?
25. What replacement token goes in: a generic `[REDACTED]` or a typed one like `[EMAIL]`? Must the text keep its length or offsets?
26. Do R4 redactions produce findings? If yes, with what kind and action values?
27. Are LinkedIn, GitHub or personal URLs, and usernames, identifiers?

**R5 and R6: sensitive data**
28. What are the allowed values for `Finding.kind` and `Finding.action`? Is `needs_review` a finding action, a document status, or an application stage? If it is a stage, how does that fit R9?
29. OQ-3 says "build only the two in AC-24". Which two? Is it identifiers plus health only, so that no other Art 9 categories and no Art 10 data are built yet?
30. Who supplies the keyword lists per category?
31. How much text gets redacted on a match: the keyword, the phrase, the sentence, the line?
32. For "Health informatics": under UK and EU, is the skill text redacted, which effectively drops it, or kept and only flagged? How do I tell false positives apart at all?
33. R6: how do I detect a photo in extracted *text*? Is there image or metadata info in `ExtractedText`? What patterns count as age and marital status?
34. Do R6 findings in UK and EU trigger review, or are they only recorded?
35. What order do the steps run in: identifiers first, then special-category data?

**R7: retention**
36. Is `RETENTION_DAYS_<jurisdiction>` an env var, a settings entry, or a field on the profile? With OQ-1 open, what should happen when it is unset: `None`, an error, or the test supplies it?
37. Where is the posting close date? What process sets `retention_until` once a posting closes, given the agent runs before that? What about postings that reopen or change their close date? Which timezone?

**R8: LLM and transfers**
38. What is the provider configuration format, and where do `uk_eu_approved`, the processor-contract status, provider location and transfer basis live?
39. Given OQ-4, should R8 check the transfer basis at all, or trust `uk_eu_approved` alone?
40. OTHER with no provider configured: `llm_allowed = False`?
41. Does anything other than the provider set `llm_allowed`, for example findings that need review?
42. "Uses rules" in AC-27: is the fallback path part of this agent, or downstream?

**R10, data and errors**
43. On a re-run, are findings replaced or appended? How are they de-duplicated?
44. Can a finding store a position or offset, or strictly only kind and action?
45. Which domain exceptions are needed, and which HTTP status codes and JSON bodies map to them? The doc gives none.
46. Should the source-ID test check IDs against `docs/design/compliance-sources.md`, or only that one is present?
