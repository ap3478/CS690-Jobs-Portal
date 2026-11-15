# Gap check reply: S-6

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-15, given only `prompts/gap_check_prompt.md` and the full text of the first draft of `S-6.md`, and told not to read any other file. Recorded verbatim. Verdicts are in `S-6-gap-adjudication.md`.

---

These are the questions I would have to guess at to build S-6 from this doc alone. I have not answered them.

**Conflicts with project rules**
1. AGENTS.md says "no databases in Milestone 1; use the in-memory store", but §2 and R5 require PostgreSQL in Docker. Which one wins? Is S-6 Milestone 1?
2. Which PostgreSQL library should I use (psycopg, SQLAlchemy, asyncpg)? requirements.txt needs approval for any of them.
3. How is the schema created: a migration tool, plain SQL files, or creating tables when the app starts?
4. What environment variable or config holds the database URL? How is "the test database" created, reset and isolated between tests?
5. Should there still be an in-memory store behind an interface for unit tests, or does everything talk to PostgreSQL?

**Offices**
6. Does an `offices` table already exist? What are its columns, and what type is its id (str, int, uuid hex)?
7. Where does `office_name` come from, and can it be null?
8. How are offices seeded for tests and for the uvicorn restart test?
9. What does "an office with no country (AC-30)" look like in the data? Where is AC-30 defined?
10. What type is `office_id` in the request body? Is a wrong type a FastAPI 422 or `office_not_found`?

**Domain interface**
11. Which fields does `PostingDraft` hold: raw input, or stripped and normalized values? Does it include `office_id`?
12. Where does validation happen: in `PostingDraft.__post_init__`, in a separate validate function (none is named), or in the API?
13. What does `normalize_skills` return: the trimmed first spelling, deduplicated, or the casefolded values?
14. Does `normalize_skills` also check skill length and count? If it raises `InvalidPosting`, how does it know the field name?
15. What attribute names do `InvalidPosting`, `PostingNotFound` and `PostingClosed` have, and what message text?
16. `PostingClosed` is declared, but closing twice returns 200. Is anything in S-6 meant to raise it? What HTTP status should it map to?

**Validation details**
17. Are stored values the stripped versions, or only the length checks done after `strip()`?
18. How is length counted: Unicode code points, grapheme clusters or bytes? Are the limits inclusive?
19. Is a skill that is empty after stripping an error or silently dropped?
20. Is the 30-skill limit counted before or after removing duplicates?
21. Does R2 matching collapse internal whitespace ("Machine  Learning")? Does it apply Unicode normalization (NFC/NFKC) before `casefold()`?
22. For the overlap rule (R3):
    - Which spelling goes in `"also required: <skill>"`: the required list's or the preferred list's?
    - If several skills overlap, which one is reported?
    - Is overlap checked before or after removing duplicates?
23. When a body breaks several rules, which error is reported, in what field order, and does 422 come before or after the office 404?
24. What exact `reason` strings should be used for too short, too long, too many skills, and a bad skill?
25. For skill errors, is `field` `required_skills`, or does it include an index such as `required_skills[2]`?
26. Are `required_skills` and `preferred_skills` required in the body, or do they default to `[]`? What about null values, extra fields and non-string list items?
27. Are newlines and control characters allowed in title, level and location?

**Auth (S-1 D5 pattern)**
28. How is a user "signed in" (cookie, header, token)? Which existing dependency do I reuse?
29. What is the exact role name ("recruiter")? Can a user hold several roles?
30. Can a recruiter close any posting, or only ones they created?
31. What is the exact JSON shape of the 401 and 403 bodies?
32. If a signed-out or wrong-role request also has a bad body, which comes first: 401/403 or 422?
33. Where does `created_by` come from? Is it ever returned?

**HTTP behaviour**
34. For timestamps:
    - Do they use a "Z" or "+00:00" suffix?
    - Do they include microseconds?
    - Should the clock be injectable for tests?
35. Is the D5 tie-break by `posting_id` ascending or descending?
36. Does a malformed `posting_id` (not 32 hex characters) return 404 `posting_not_found` or 422?
37. Should the 201 response include a `Location` header?
38. Should closing record who closed the posting? How should two closes running at the same time keep "first `closed_at`"?
39. Can titles repeat, so that identical postings are allowed?
40. R6 says a refused request changes nothing. Must the posting and its skills be written in one database transaction?

**Database columns**
41. How is `status` stored (text, enum, check constraint)? Is `kind` stored the same way?
42. What does the `posting_skills` table use as its primary key or unique constraint, given that duplicates are removed?
43. Are `created_at` and `closed_at` stored as `timestamptz`?

**Tests and scope**
44. For the AC-12 restart test:
    - What command and port start the separate uvicorn process?
    - How does it find the database, and is Docker started by the test or assumed to be running?
    - Who creates the schema before the first start?
45. Which files may I change? AGENTS.md says only those named in the task prompt, and the doc names none besides the test file.
46. Does anything about retention (AG-4 R7) or A-5 need building now, beyond setting `closed_at`?
