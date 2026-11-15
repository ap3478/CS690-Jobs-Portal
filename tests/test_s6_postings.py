"""Acceptance tests for S-6, post a job (docs/design/S-6.md).

Written from AC-11 and AC-12 in backlog/backlog.md before any S-6 code existed. S-6 is not
built yet, so each test is skipped with a reason naming its AC. Do not delete or weaken
these tests; remove a skip only when S-6 is built.
"""
from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
RECRUITER = "recruiter.us@example.com"
APPLICANT = "applicant.uk@example.com"

JOB = {
    "title": "Platform Engineer",
    "description": "Build and run the trading platform's data services.",
    "level": "Senior (L5)",
    "location": "London, hybrid",
    "office_id": "uk-lon",
    "required_skills": ["Java", "PostgreSQL"],
    "preferred_skills": ["Kubernetes"],
}


# AC-11: Given a recruiter is signed in, When they post a job with title, description, level,
# location, and required and preferred skills, Then the internal board lists the posting with
# its level and location.
@pytest.mark.skip(reason="AC-11: S-6 not built yet")
def test_ac11_recruiter_posts_job_board_lists_level_and_location(sign_in):
    from fastapi.testclient import TestClient

    from jobsboard.api import app

    recruiter = sign_in(TestClient(app), RECRUITER)
    created = recruiter.post("/postings", json=JOB)
    assert created.status_code == 201
    posting_id = created.json()["posting_id"]

    employee = sign_in(TestClient(app), APPLICANT)  # the board is for every employee
    board = employee.get("/postings")
    assert board.status_code == 200
    listed = [p for p in board.json()["postings"] if p["posting_id"] == posting_id]
    assert len(listed) == 1
    assert listed[0]["level"] == "Senior (L5)"
    assert listed[0]["location"] == "London, hybrid"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _start_server(port: int) -> subprocess.Popen:
    env = {**os.environ, "PYTHONPATH": str(REPO_ROOT / "src")}  # the test database URL is set by conftest
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "jobsboard.api:app", "--port", str(port), "--log-level", "warning"],
        cwd=REPO_ROOT, env=env,
    )
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return proc
        except OSError:
            time.sleep(0.1)
    proc.kill()
    raise RuntimeError("the API server did not start")


def _stop_server(proc: subprocess.Popen) -> None:
    proc.terminate()
    proc.wait(timeout=10)


# AC-12: Given a posting is listed on the board, When the server restarts, Then the board still
# lists the posting with the same fields.
@pytest.mark.skip(reason="AC-12: S-6 not built yet")
def test_ac12_posting_survives_server_restart():
    import httpx

    from conftest import TEST_PASSWORD

    port = _free_port()
    base = f"http://127.0.0.1:{port}"

    server = _start_server(port)
    try:
        with httpx.Client(base_url=base) as c:
            assert c.post("/auth/login", json={"email": RECRUITER, "password": TEST_PASSWORD}).status_code == 200
            created = c.post("/postings", json=JOB)
            assert created.status_code == 201
            before = created.json()
    finally:
        _stop_server(server)

    server = _start_server(port)  # a new process: nothing survives except the database
    try:
        with httpx.Client(base_url=base) as c:
            assert c.post("/auth/login", json={"email": APPLICANT, "password": TEST_PASSWORD}).status_code == 200
            board = c.get("/postings").json()["postings"]
            assert before["posting_id"] in [p["posting_id"] for p in board]
            after = c.get(f"/postings/{before['posting_id']}").json()
    finally:
        _stop_server(server)

    assert after == before
