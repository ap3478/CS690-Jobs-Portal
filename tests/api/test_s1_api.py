"""S-1 acceptance tests over HTTP (AC-1 to AC-4, backlog/backlog.md; docs/design/S-1.md).

Stage moves go through E5 `POST /applications/{id}/stage`; the pipeline view is E6
`GET /postings/{id}/pipeline` (docs/backend-design.md §3.2). Expected values come from the ACs
and the contract, not from the code.
"""
from __future__ import annotations


def _move(client, application_id: str, to_stage: str):
    return client.post(f"/applications/{application_id}/stage", json={"to_stage": to_stage})


# AC-1: Given an application for posting P is at Applied, When the recruiter moves it to Screened,
# Then the pipeline view for P lists the application under Screened and no longer under Applied.
def test_ac1_move_applied_to_screened_lists_it_under_screened(recruiter, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    app_id = apply(applicant_client(), p)

    resp = _move(recruiter, app_id, "Screened")

    assert resp.status_code == 200  # E5 success
    assert resp.json()["application_id"] == app_id
    assert resp.json()["stage"] == "Screened"
    stages = pipeline(p)
    assert stages["Screened"] == [app_id]
    assert app_id not in stages["Applied"]
    # INV-5: listed in exactly one stage list.
    assert sum(app_id in ids for ids in stages.values()) == 1


# AC-2: Given an application for posting P is at Applied, When the recruiter tries to move it
# straight to Interview, Then the request is refused with an "invalid transition" error naming
# Applied and Interview, and the pipeline view for P still lists it under Applied.
def test_ac2_skip_applied_to_interview_refused_and_still_applied(recruiter, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    app_id = apply(applicant_client(), p)
    before = pipeline(p)

    resp = _move(recruiter, app_id, "Interview")

    # Contract §3.1 example body and E5 409 invalid_transition with from_stage and to_stage.
    assert resp.status_code == 409
    assert resp.json() == {"detail": {"error": "invalid_transition", "from_stage": "Applied", "to_stage": "Interview"}}
    after = pipeline(p)
    assert after["Applied"] == [app_id]
    assert after == before  # INV-4: a refused request changes no stored data


# AC-3: Given an application for posting P is at Interview, When the recruiter moves it to
# Rejected, Then the pipeline view for P lists the application under Rejected.
def test_ac3_move_interview_to_rejected_lists_it_under_rejected(recruiter, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    app_id = apply(applicant_client(), p)
    # Arrange "at Interview" through allowed moves only (INV-3: Applied -> Screened -> Interview).
    assert _move(recruiter, app_id, "Screened").status_code == 200
    assert _move(recruiter, app_id, "Interview").status_code == 200
    assert pipeline(p)["Interview"] == [app_id]

    resp = _move(recruiter, app_id, "Rejected")

    assert resp.status_code == 200
    assert resp.json()["stage"] == "Rejected"
    stages = pipeline(p)
    assert stages["Rejected"] == [app_id]
    assert sum(app_id in ids for ids in stages.values()) == 1  # INV-5


# AC-4: Given an application for posting P is at Rejected, When the recruiter tries to move it to
# Screened, Then the request is refused with an "invalid transition" error naming Rejected and
# Screened, and the pipeline view for P still lists it under Rejected.
def test_ac4_rejected_to_screened_refused_and_still_rejected(recruiter, applicant_client, posting, apply, pipeline):
    p = posting(["Java"])
    app_id = apply(applicant_client(), p)
    assert _move(recruiter, app_id, "Rejected").status_code == 200  # INV-3: Applied -> Rejected allowed
    before = pipeline(p)
    assert before["Rejected"] == [app_id]

    resp = _move(recruiter, app_id, "Screened")

    assert resp.status_code == 409
    assert resp.json() == {"detail": {"error": "invalid_transition", "from_stage": "Rejected", "to_stage": "Screened"}}
    after = pipeline(p)
    assert after["Rejected"] == [app_id]
    assert after == before  # INV-4
