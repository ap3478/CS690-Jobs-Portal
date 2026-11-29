"""Property-based test (handout 6b) for INV-3 and INV-5 (docs/backend-design.md §2).

INV-3: a stage changes only to a stage in allowed_next of its current stage; anything else is
       refused with 409 and changes nothing (INV-4).
INV-5: each application of a posting appears in exactly one stage list of the pipeline view.

Hypothesis sends a random sequence of stage-move requests over HTTP (FastAPI TestClient) to a
fresh application in the test database: valid moves, invalid moves (skips, backward, same stage,
out of a final stage), unknown stage names (422) and unknown application ids (404). After EVERY
request it reads the pipeline and checks both rules against a model of S-1 R1 written here from
the design doc, not imported from the code.
"""
from __future__ import annotations

import uuid

from fastapi.testclient import TestClient
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

# S-1 R1 with S-10's Withdrawn, copied from docs/design/S-1.md §6 (the model under test).
ALLOWED = {
    "Applied": {"Screened", "Rejected", "Withdrawn"},
    "Screened": {"Interview", "Rejected", "Withdrawn"},
    "Interview": {"Offer", "Rejected", "Withdrawn"},
    "Offer": {"Withdrawn"},
    "Rejected": set(),
    "Withdrawn": set(),
}
STAGES = list(ALLOWED)

request = st.one_of(
    st.tuples(st.just("move"), st.sampled_from(STAGES)),                      # valid or invalid move
    st.tuples(st.just("bad_name"), st.sampled_from(["screened", "Hired", "", "OFFER"])),  # 422
    st.tuples(st.just("unknown_id"), st.sampled_from(STAGES)),                # 404
)


def _clients() -> tuple[TestClient, str, str]:
    """A signed-in recruiter, a new posting and one application to it at Applied."""
    from conftest import TEST_PASSWORD, acknowledged
    from jobsboard.api import app
    from jobsboard.auth.admin import add_user
    from jobsboard.auth.models import Role
    from jobsboard.db.engine import transaction

    recruiter = TestClient(app)
    assert recruiter.post("/auth/login", json={"email": "recruiter.us@example.com",
                                               "password": TEST_PASSWORD}).status_code == 200
    posting_id = recruiter.post("/postings", json={
        "title": f"Property {uuid.uuid4().hex[:8]}", "description": "x", "level": "Mid",
        "location": "New York", "office_id": "us-nyc"}).json()["posting_id"]
    email = f"prop-{uuid.uuid4().hex[:10]}@example.com"
    with transaction() as s:
        add_user(s, email, "Property Person", Role.APPLICANT, "us-nyc", TEST_PASSWORD)
    applicant = TestClient(app)
    assert applicant.post("/auth/login", json={"email": email, "password": TEST_PASSWORD}).status_code == 200
    resp = applicant.post(f"/postings/{posting_id}/applications", json=acknowledged(applicant, posting_id))
    assert resp.status_code == 201
    return recruiter, posting_id, resp.json()["application_id"]


@settings(max_examples=60, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.lists(request, min_size=1, max_size=12))
def test_inv3_inv5_random_stage_requests_keep_the_pipeline_consistent(requests):
    recruiter, posting_id, app_id = _clients()
    expected = "Applied"
    for kind, value in requests:
        target = f"no-such-{uuid.uuid4().hex[:6]}" if kind == "unknown_id" else app_id
        resp = recruiter.post(f"/applications/{target}/stage", json={"to_stage": value})

        if kind == "bad_name":
            assert resp.status_code == 422
        elif kind == "unknown_id":
            assert resp.status_code == 404
        elif value in ALLOWED[expected]:  # INV-3: an allowed move succeeds
            assert resp.status_code == 200, resp.text
            expected = value
        else:  # INV-3: anything else is 409 naming both stages
            assert resp.status_code == 409
            assert resp.json()["detail"] == {"error": "invalid_transition", "from_stage": expected,
                                             "to_stage": value}

        stages = recruiter.get(f"/postings/{posting_id}/pipeline").json()["stages"]
        # INV-5: exactly one list holds the application, and it is the model's stage (INV-3, INV-4).
        holding = [name for name, ids in stages.items() if app_id in ids]
        assert holding == [expected]
        assert sum(len(ids) for ids in stages.values()) == 1
