"""S-3 acceptance tests over HTTP (AC-6 to AC-8, backlog/backlog.md; docs/design/S-3.md).

The ranked list is read through E7 `GET /postings/{id}/ranked` (docs/backend-design.md §3.2).
Fit scores are arranged with the `scored` fixture (see its docstring for why that setup is not
over HTTP). Expected values come from the ACs and the contract, not from the code.
"""
from __future__ import annotations

FLAG = "Does not meet minimum"  # AC-6, AC-8 wording; E7 `flag` value


def _ranked(recruiter, posting_id: str) -> list[dict]:
    resp = recruiter.get(f"/postings/{posting_id}/ranked")
    assert resp.status_code == 200, resp.text
    return resp.json()


# AC-6: Given posting P requires {Java, kdb+}; applicant A has both with fit score 40; applicant B
# has only Java with fit score 90. When the recruiter opens the ranked list for P, Then A is listed
# above B, and B shows the flag "Does not meet minimum" while A shows no flag.
# INV-12 (flag exactly when meets_minimum is false), INV-13 (no flagged entry above a qualified one).
def test_ac6_qualified_a_listed_above_flagged_b(recruiter, new_applicant, posting, apply, scored):
    p = posting(["Java", "kdb+"])
    b = apply(new_applicant(), p)  # B applies first, so applied_at cannot explain the order
    a = apply(new_applicant(), p)
    scored(a, 40, matched_required=["Java", "kdb+"], missing_required=[])
    scored(b, 90, matched_required=["Java"], missing_required=["kdb+"])

    ranked = _ranked(recruiter, p)

    assert [e["application_id"] for e in ranked] == [a, b]
    by_id = {e["application_id"]: e for e in ranked}
    assert by_id[a]["flag"] is None
    assert by_id[a]["meets_minimum"] is True
    assert by_id[b]["flag"] == FLAG
    assert by_id[b]["meets_minimum"] is False
    assert by_id[b]["missing_required"] == ["kdb+"]


# AC-7: Given posting P requires {Java}; applicants A, B, C all have Java, with fit scores 55, 80,
# 70. When the recruiter opens the ranked list for P, Then the list shows B, C, A in that order,
# with no flags. INV-13 (within a group fit_score never increases).
def test_ac7_qualified_ordered_b_c_a_by_fit_score(recruiter, new_applicant, posting, apply, scored):
    p = posting(["Java"])
    a = apply(new_applicant(), p)
    b = apply(new_applicant(), p)
    c = apply(new_applicant(), p)
    scored(a, 55, matched_required=["Java"], missing_required=[])
    scored(b, 80, matched_required=["Java"], missing_required=[])
    scored(c, 70, matched_required=["Java"], missing_required=[])

    ranked = _ranked(recruiter, p)

    assert [e["application_id"] for e in ranked] == [b, c, a]
    assert [e["fit_score"] for e in ranked] == [80, 70, 55]
    assert all(e["flag"] is None for e in ranked)


# AC-8: Given posting P requires {Java, kdb+}; applicant B (stage Applied) has only Java. When the
# recruiter opens the ranked list for P, Then B still appears in the list, flagged "Does not meet
# minimum", and B's stage is still Applied. INV-14 (no one dropped), INV-15 (reading the ranked
# list changes no stage).
def test_ac8_flagged_b_kept_and_stage_still_applied(recruiter, new_applicant, posting, apply, scored, pipeline):
    p = posting(["Java", "kdb+"])
    b = apply(new_applicant(), p)
    scored(b, 75, matched_required=["Java"], missing_required=["kdb+"])
    before = pipeline(p)
    assert before["Applied"] == [b]

    ranked = _ranked(recruiter, p)

    assert [e["application_id"] for e in ranked] == [b]
    assert ranked[0]["flag"] == FLAG
    after = pipeline(p)  # E6: B's stage after opening the ranked list
    assert after["Applied"] == [b]
    assert after == before  # INV-15
