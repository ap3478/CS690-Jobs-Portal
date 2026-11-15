"""HTTP API: S-1 pipeline (docs/design/S-1.md §4), sign-in, and the S-18 workflow page.

Applications are stored in PostgreSQL. Moving a stage, the pipeline view and the workflow
page are recruiter-only (Phase 0 step 5); creating an application stays open until S-7.
S-6 postings: create and close (recruiter), the board and posting detail (any signed-in user)."""
from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import asdict
from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StrictStr, field_validator

from jobsboard.auth.web import (
    CurrentUser,
    Forbidden,
    InvalidCredentials,
    NotSignedIn,
    Recruiter,
    forbidden_response,
    invalid_credentials_response,
    not_signed_in_response,
)
from jobsboard.auth.web import router as auth_router
from jobsboard.db import postings as posting_store
from jobsboard.db.engine import transaction
from jobsboard.db.stores import SqlApplicationStore, application_exists
from jobsboard.orchestrator.views import runs_for_subject
from jobsboard.pipeline import (
    Application,
    ApplicationNotFound,
    ApplicationRepository,
    InvalidTransition,
    Stage,
    move_stage,
)
from jobsboard.postings import InvalidPosting, OfficeNotFound, PostingNotFound, make_draft

app = FastAPI(title="Internal Jobs Board")
app.include_router(auth_router)


@app.exception_handler(NotSignedIn)
def _not_signed_in(_: Request, __: NotSignedIn) -> JSONResponse:
    return not_signed_in_response()


@app.exception_handler(Forbidden)
def _forbidden(_: Request, __: Forbidden) -> JSONResponse:
    return forbidden_response()


@app.exception_handler(InvalidCredentials)
def _invalid_credentials(_: Request, __: InvalidCredentials) -> JSONResponse:
    return invalid_credentials_response()


def get_store() -> Iterator[ApplicationRepository]:
    """One PostgreSQL transaction per request: committed on success, rolled back if the
    request raises (including a refused move), so a failed request changes nothing (S-1.md R4)."""
    with transaction() as session:
        yield SqlApplicationStore(session)


Store = Annotated[ApplicationRepository, Depends(get_store)]


class CreateApplicationBody(BaseModel):
    applicant_id: StrictStr

    @field_validator("applicant_id")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("applicant_id must not be empty")  # S-1.md §4, §5
        return v


class MoveStageBody(BaseModel):
    to_stage: Stage


@app.exception_handler(ApplicationNotFound)
def _not_found(_: Request, exc: ApplicationNotFound) -> JSONResponse:
    # S-1.md §4: unknown application id returns 404 and changes nothing (R4).
    return JSONResponse(
        status_code=404,
        content={"detail": {"error": "application_not_found", "application_id": exc.application_id}},
    )


@app.exception_handler(InvalidTransition)
def _invalid_transition(_: Request, exc: InvalidTransition) -> JSONResponse:
    # S-1.md R2 and §4: a refused move returns 409 naming both stages.
    return JSONResponse(
        status_code=409,
        content={"detail": {
            "error": "invalid_transition",
            "from_stage": exc.from_stage.value,
            "to_stage": exc.to_stage.value,
        }},
    )


def _to_json(a: Application) -> dict:
    d = asdict(a)
    d["stage"] = a.stage.value
    return d


@app.post("/postings/{posting_id}/applications", status_code=201)
def create_application(posting_id: str, body: CreateApplicationBody, store: Store) -> dict:
    return _to_json(store.create(posting_id, body.applicant_id))


@app.post("/applications/{application_id}/stage")
def change_stage(
    application_id: str, body: MoveStageBody, store: Store, _user: Recruiter
) -> dict:
    return _to_json(move_stage(store, application_id, body.to_stage))


@app.get("/postings/{posting_id}/pipeline")
def pipeline(posting_id: str, store: Store, _user: Recruiter) -> dict:
    stages: dict[str, list[str]] = {s.value: [] for s in Stage}
    for a in store.list_for_posting(posting_id):
        stages[a.stage.value].append(a.application_id)
    return {"posting_id": posting_id, "stages": stages}


@app.get("/applications/{application_id}/workflow")
def workflow(application_id: str, _user: Recruiter) -> dict:
    """S-18 workflow page data: every run for the application with each step attempt's
    status, attempt number, error and timings (architecture.md §4.4). Recruiter-only."""
    with transaction() as session:
        if not application_exists(session, application_id):
            raise ApplicationNotFound(application_id)
        return {"application_id": application_id, "runs": runs_for_subject(session, application_id)}


# --- S-6 postings (docs/design/S-6.md) -------------------------------------------------------


def get_clock() -> Callable[[], datetime]:
    """The UTC clock (S-6 D8); tests may override it with app.dependency_overrides."""
    return lambda: datetime.now(UTC)


Clock = Annotated[Callable[[], datetime], Depends(get_clock)]


class PostingBody(BaseModel):
    title: StrictStr
    description: StrictStr
    level: StrictStr
    location: StrictStr
    office_id: StrictStr
    required_skills: list[StrictStr] = []
    preferred_skills: list[StrictStr] = []


@app.exception_handler(InvalidPosting)
def _invalid_posting(_: Request, exc: InvalidPosting) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": {"error": "invalid_posting", "field": exc.field, "reason": exc.reason}},
    )


@app.exception_handler(PostingNotFound)
def _posting_not_found(_: Request, exc: PostingNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=404, content={"detail": {"error": "posting_not_found", "posting_id": exc.posting_id}}
    )


@app.exception_handler(OfficeNotFound)
def _office_not_found(_: Request, exc: OfficeNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=404, content={"detail": {"error": "office_not_found", "office_id": exc.office_id}}
    )


@app.post("/postings", status_code=201)
def create_posting(body: PostingBody, user: Recruiter, now: Clock) -> dict:
    draft = make_draft(
        body.title, body.description, body.level, body.location, body.office_id,
        body.required_skills, body.preferred_skills,
    )
    with transaction() as session:
        return posting_store.create_posting(session, draft, user.id, now=now)


@app.get("/postings")
def board(_user: CurrentUser) -> dict:
    with transaction() as session:
        return {"postings": posting_store.list_open(session)}


@app.get("/postings/{posting_id}")
def posting_detail(posting_id: str, _user: CurrentUser) -> dict:
    with transaction() as session:
        return posting_store.get_posting(session, posting_id)


@app.post("/postings/{posting_id}/close")
def close_posting(posting_id: str, _user: Recruiter, now: Clock) -> dict:
    with transaction() as session:
        return posting_store.close_posting(session, posting_id, now=now)
