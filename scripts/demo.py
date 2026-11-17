"""A narrated walkthrough of the running jobs board, for `./demo.sh`.

Runs inside a throwaway app container on the Compose network and talks to the app over HTTP, as a
browser or client would. Every account is a seeded `@example.com` demo account; every resume is made
up here. Nothing is deleted except the one application the walkthrough erases on purpose. Each run
makes new postings, so it can be run again.
"""
from __future__ import annotations

import io
import os
import sys
import time
from datetime import datetime

import httpx

BASE = os.environ.get("DEMO_BASE_URL", "http://app:8000")
PASSWORD = os.environ.get("JOBSBOARD_SEED_PASSWORD", "")
RECRUITER, MANAGER = "recruiter.us@example.com", "manager.us@example.com"
US, UK, IE = "applicant.us@example.com", "applicant.uk@example.com", "applicant.ie@example.com"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


# --- output -------------------------------------------------------------------------------------


def step(n: int, title: str) -> None:
    print(f"\n\033[1m{n}. {title}\033[0m")


def say(text: str) -> None:
    print(f"   {text}")


# --- clients ------------------------------------------------------------------------------------


def sign_in(email: str) -> httpx.Client:
    client = httpx.Client(base_url=BASE, timeout=30)
    resp = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    if resp.status_code != 200:
        sys.exit(f"Could not sign in as {email} ({resp.status_code}). Is the seed password right?")
    return client


def check(resp: httpx.Response, expected: int = 200) -> dict:
    if resp.status_code != expected:
        sys.exit(f"Unexpected {resp.status_code} from {resp.request.method} {resp.request.url.path}: {resp.text}")
    return resp.json()


# --- made-up resumes ----------------------------------------------------------------------------


def docx_resume(lines: list[str]) -> bytes:
    from docx import Document

    d = Document()
    for line in lines:
        d.add_paragraph(line)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def png_scan(lines: list[str]) -> bytes:
    """A scanned-looking resume image, read later by OCR (S-14)."""
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype("DejaVuSans.ttf", 30)
    img = Image.new("L", (1700, 120 + 52 * len(lines)), 255)
    draw = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        draw.text((120, 60 + 52 * i), line, fill=0, font=font)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


# --- helpers ------------------------------------------------------------------------------------


def apply(client: httpx.Client, posting_id: str) -> str:
    notice = check(client.get(f"/postings/{posting_id}/privacy-notice"))
    body = {"notice_acknowledged": True, "notice_version": notice["notice_version"]}
    return check(client.post(f"/postings/{posting_id}/applications", json=body), 201)["application_id"]


def document_run(
    recruiter: httpx.Client, application_id: str, *, wait_for: tuple[str, ...], timeout: int = 180
) -> dict:
    """Poll the workflow page until the newest document run reaches one of `wait_for`."""
    deadline = time.time() + timeout
    while True:
        runs = [r for r in check(recruiter.get(f"/applications/{application_id}/workflow"))["runs"]
                if r["workflow"] == "document"]
        if runs and runs[-1]["status"] in wait_for:
            return runs[-1]
        if time.time() > deadline:
            sys.exit(f"The document run for {application_id} did not finish in {timeout} s (is the worker up?)")
        time.sleep(2)


def show_steps(run: dict) -> None:
    steps = " → ".join(f"{s['step']} ({s['status']})" for s in run["steps"])
    say(f"workflow: {run['status']}: {steps}")


def move(recruiter: httpx.Client, application_id: str, *stages: str) -> None:
    for stage in stages:
        check(recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": stage}))


def latest_notices(client: httpx.Client, title: str, limit: int = 6) -> list[str]:
    notes = check(client.get("/me/notifications"))["notifications"]
    return [n["text"] for n in reversed(notes) if title in n["text"]][-limit:]


# --- the walkthrough ----------------------------------------------------------------------------


def main() -> int:
    if not PASSWORD:
        sys.exit("JOBSBOARD_SEED_PASSWORD is not set.")
    stamp = datetime.now().strftime("%H:%M:%S")
    title = f"Demo: Backend Engineer ({stamp})"

    recruiter = sign_in(RECRUITER)
    manager = sign_in(MANAGER)
    us, uk, ie = sign_in(US), sign_in(UK), sign_in(IE)

    step(1, "A recruiter posts a job (S-6) and assigns a hiring manager (S-11)")
    posting = check(recruiter.post("/postings", json={
        "title": title, "description": "Services for the trading desk.", "level": "Senior",
        "location": "New York", "office_id": "us-nyc",
        "required_skills": ["Java", "PostgreSQL"], "preferred_skills": ["Kubernetes", "SQL"],
        "hiring_manager_email": MANAGER}), 201)
    posting_id = posting["posting_id"]
    say(f"'{title}': required Java, PostgreSQL; preferred Kubernetes, SQL; hiring manager: Morgan Manager")

    step(2, "Three employees read the privacy notice and apply (S-7, S-17)")
    apps = {}
    for label, client in (("US (Alex, reports to Morgan Manager)", us), ("UK (Sam)", uk), ("Ireland (Jordan)", ie)):
        notice = check(client.get(f"/postings/{posting_id}/privacy-notice"))
        apps[label] = apply(client, posting_id)
        entry = [a for a in check(client.get("/me/applications"))["applications"]
                 if a["application_id"] == apps[label]][0]
        say(f"{label}: jurisdiction {notice['jurisdiction']}, notice from {notice['controller']['legal_entity']}; "
            f"their list shows \"{entry['status']}\"")
    us_app, uk_app, ie_app = apps.values()

    step(3, "Each uploads a resume; the worker runs the seven-step workflow (S-8, S-18)")
    check(us.post(f"/applications/{us_app}/documents", files={"file": ("alex-resume.docx", docx_resume([
        "Alex Applicant", "Email: applicant.us@example.com", "Experience: payments platform, 6 years",
        "Skills: Java, Kubernetes, SQL"]), DOCX)}), 202)
    check(ie.post(f"/applications/{ie_app}/documents", files={"file": ("jordan-scan.png", png_scan([
        "Jordan Applicant", "Experience", "Senior Engineer, Example Group (2019-2026)",
        "Built trading services in Java on PostgreSQL, deployed with Kubernetes.",
        "Led data migrations and wrote runbooks for every service we owned.",
        "Skills", "Java, PostgreSQL, Kubernetes, Docker"]), "image/png")}), 202)
    check(uk.post(f"/applications/{uk_app}/documents", files={"file": ("sam-resume.docx", docx_resume([
        "Sam Applicant", "Phone: +44 20 7946 0958", "Date of birth: 3 March 1990",
        "Health: I have type 1 diabetes.", "Skills: Java, PostgreSQL, SQL"]), DOCX)}), 202)
    say("Alex: a Word file. Jordan: a PNG scan (read by OCR, S-14). Sam: a Word file that mentions health.")

    run = document_run(recruiter, us_app, wait_for=("done", "failed", "rejected"))
    say("Alex:")
    show_steps(run)
    run = document_run(recruiter, ie_app, wait_for=("done", "failed", "rejected", "paused"))
    say("Jordan (OCR):")
    show_steps(run)
    run = document_run(recruiter, uk_app, wait_for=("paused", "done", "failed", "rejected"))
    say("Sam (UK):")
    show_steps(run)
    if run["status"] == "paused":
        say(f"Held for review at '{run['current_step']}': {run['reason']} (AG-4; UK rules, A-17)")
        say("The recruiter approves it (POST /workflow-runs/{run_id}/approve, S-18) and the worker carries on.")
        check(recruiter.post(f"/workflow-runs/{run['run_id']}/approve"))
        run = document_run(recruiter, uk_app, wait_for=("done", "failed", "rejected"))
        show_steps(run)

    step(4, "The recruiter sees fit scores, explanations and the ranked list (S-3, S-4, S-12)")
    for name, app_id in (("Alex", us_app), ("Sam", uk_app), ("Jordan", ie_app)):
        shown = check(recruiter.get(f"/applications/{app_id}"))
        say(f"{name}: fit {shown['fit_score']}, meets minimum: {shown['meets_minimum']}")
        say(f"   \"{shown['explanation']}\"")
    for i, e in enumerate(check(recruiter.get(f"/postings/{posting_id}/ranked")), 1):
        who = {us_app: "Alex", uk_app: "Sam", ie_app: "Jordan"}[e["application_id"]]
        flag = f", flag: {e['flag']}" if e["flag"] else ""
        say(f"#{i} {who}: fit {e['fit_score']}{flag}")

    step(5, "The recruiter shortlists all three; the hiring manager compares them (S-1, S-11)")
    for app_id in (us_app, uk_app, ie_app):
        move(recruiter, app_id, "Screened", "Interview")
    comparison = check(manager.get(f"/postings/{posting_id}/comparison"))
    for c in comparison["candidates"]:
        say(f"{c['display_name']}: fit {c['fit_score']}, matched {c['matched_required']}, "
            f"missing {c['missing_required']}")
    say(f"Hidden from the manager: {comparison['hidden_count']} (Alex reports to Morgan Manager, so S-5 hides him)")

    step(6, "Outcomes: a rejection, a withdrawal, and an erasure (S-13, S-10, S-9)")
    move(recruiter, us_app, "Rejected")
    entry = [a for a in check(us.get("/me/applications"))["applications"] if a["application_id"] == us_app][0]
    say(f"Alex is rejected. His list shows \"{entry['status']}\", reached \"{entry['last_stage_reached']}\", "
        f"contact {entry['feedback_contact']['display_name']} ({entry['feedback_contact']['email']})")
    check(ie.post(f"/applications/{ie_app}/withdraw"))
    stages = check(recruiter.get(f"/postings/{posting_id}/pipeline"))["stages"]
    say(f"Jordan withdraws. Pipeline: Withdrawn {len(stages['Withdrawn'])}, Rejected {len(stages['Rejected'])}, "
        f"Interview {len(stages['Interview'])}")
    request = check(uk.post(f"/applications/{uk_app}/erasure"), 202)
    say(f"Sam asks for erasure (request {request['request_id'][:8]}…); the application is hidden at once:")
    say(f"   recruiter's view of it now: {recruiter.get(f'/applications/{uk_app}').status_code} (not found)")
    for _ in range(60):
        done = check(uk.get(f"/erasure-requests/{request['request_id']}"))
        if done["status"] == "done":
            break
        time.sleep(2)
    say(f"   erasure request: {done['status']}")

    step(7, "What the applicants were told, in-app only and never their manager (S-2, S-5)")
    time.sleep(4)
    for name, client in (("Alex", us), ("Jordan", ie)):
        say(f"{name}:")
        for text in latest_notices(client, title):
            say(f"   - {text}")
    manager_notes = latest_notices(manager, title)
    say(f"Morgan Manager (Alex's manager): {len(manager_notes)} notices about this posting")

    print("\n\033[1mDone.\033[0m The system is still running.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
