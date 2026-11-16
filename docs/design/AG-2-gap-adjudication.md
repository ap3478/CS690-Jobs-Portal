# Gap check adjudication: AG-2 (Sentinel)

Each question from `AG-2-gap-check-reply.md` is marked **Real gap** (then decided in `AG-2.md`) or **Answered**. Section references are to the revised `AG-2.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-15, for review by Aditya Pothuri. Decisions taken by Aditya in the session are marked **(Aditya)**.

**Design change.** Malware is scanned first, before any type or structure check, and Sentinel now also makes the type, encryption and damage refusals Porter used to make (AG-2 D3, AG-1 D3). See the note in `AG-1-gap-adjudication.md`.

| # | Verdict | Resolution |
| --- | --- | --- |
| 1 | Real gap | §4 Built on (see AG-1 §4): `run(input, ctx) -> AgentResult`. |
| 2 | Real gap | §4 lists `StoredFile`'s fields. |
| 3 | Real gap | §4: no output on `reject`. |
| 4 | Real gap | §4 and §5: the reason in `AgentResult.reason`; the signature stored in `scan_signature`, not returned. |
| 5 | Real gap | §4: a binary file object. |
| 6 | Real gap | R1: ClamAV's full version string; D2 gives the value if ClamAV is ever cut. |
| 7 | Real gap | §4: no domain errors; outcomes are `AgentResult`s; the HTTP side is S-8's. |
| 8 | Real gap | §6: ClamAV first, then R2 to R5 in order; the first that applies wins. |
| 9 | Real gap | R1: `retry`; nothing else is decided until a scan succeeds. |
| 10 | Real gap | R1 and §4: every `ScannerUnavailable` case; 30 s timeout. |
| 11 | Real gap | §5: stays `quarantined`; S-8 shows `failed` from the run. |
| 12 | Answered | §4 Built on: the Conductor's 3 attempts, 10 s and 60 s. |
| 13 | Real gap | R2: only `pdf` and `docx`; anything else `"unsupported_type"`. |
| 14 | Real gap | §4: AG-1's `detected_type`, from content only. |
| 15 | Real gap | R5b: both. |
| 16 | Real gap | R4: `"corrupt"`, after the ClamAV scan. |
| 17 | Real gap | R3: refused as `"encrypted"`. |
| 18 | Real gap | R1 runs first on every file, so a non-PDF named `.pdf` is scanned before any parsing. |
| 19 | Real gap | R5b **(Aditya)**: printer settings allowed; embeddings refused. |
| 20 | Real gap | R5b **(Aditya)**: by part name; ActiveX, `altChunk` and external templates refused. |
| 21 | Real gap | R5c: `/GoTo` allowed; `/AA` with JavaScript or Launch refused. |
| 22 | Real gap | R5c: yes, both. |
| 23 | Real gap | R5c: `/RichMedia` and `/XFA` refused; `/SubmitForm` and `/URI` allowed. |
| 24 | Real gap | R5c: `pypdf` normalises names. |
| 25 | Real gap | R5c: `pypdf` decodes object streams. |
| 26 | Real gap | R5c: parsed with `pypdf` (already a dependency), so text is never mistaken for a name. |
| 27 | Real gap | R5a: MiB; strictly over. |
| 28 | Real gap | R5a: actual decompressed total against the file size on disk. |
| 29 | Real gap | R5a: never trust headers; decompress with a running cap. |
| 30 | Real gap | R5a: at most 10,000 entries; nested archives not opened. |
| 31 | Real gap | D4: `pypdf`'s own limits; a known gap. |
| 32 | Real gap | §4: `Storage.move`; `quarantine/` becomes `clean/` in the key. |
| 33 | Real gap | R7 and R8: an atomic rename; a crash before the row update is finished on the next run. |
| 34 | Real gap | S-8 §5 (migration `0007`); `quarantined` when AG-2 starts. |
| 35 | Real gap | §4: the agent, through `jobsboard.db.documents`, its own columns only. |
| 36 | Real gap | §5: reason and signature always; engine version whenever ClamAV answered. |
| 37 | Real gap | R6: no retention job; refused files are deleted at once. |
| 38 | Real gap | R8: return the stored reject; rebuilt from the row. |
| 39 | Real gap | R8: `retry`, then the run fails. |
| 40 | Real gap | R8: the Conductor runs one step of a run at a time. |
| 41 | Real gap | R7: the SHA-256 from AG-1, re-checked after the move. |
| 42 | Answered | `compose.yaml` already has the `clamd` service (D1). |
| 43 | Answered | §4 Built on: `CLAMD_HOST`, `CLAMD_PORT`, `CLAMD_TIMEOUT_SECONDS`. |
| 44 | Answered | D1: the CI test job already runs ClamAV; signatures are cached in the `clamav-db` volume. |
| 45 | Real gap | D1: clamd's default limit is far above the 10 MiB cap. |
| 46 | Real gap | D2: not in effect; ClamAV is built. |
| 47 | Real gap | §9: AC tests written now and skipped; contract tests by the build task first. |
| 48 | Real gap | §9: a fake that reports the EICAR string as infected; added to `jobsboard.adapters.clamav` by the build. |
| 49 | Real gap | §9: made at test time, never committed. |
| 50 | Real gap | §9: Phase 3; real clamd; pass criteria given; not in CI. |
| 51 | Real gap | S-8 §9 orders the tasks and lists the files. |
| 52 | Real gap | OQ-1: only `reason`; nothing more is built for notification. |
| 53 | Real gap | D5: document id, reason code, signature name only. |

Totals: 49 real gaps decided; 4 answered. New decision by Aditya: R5b's DOCX list (D3).
