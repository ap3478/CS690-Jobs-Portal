"""HTTP API: S-1 pipeline (docs/design/S-1.md §4), sign-in, and the S-18 workflow page.

Applications are stored in PostgreSQL. Moving a stage, the pipeline view and the workflow
page are recruiter-only (Phase 0 step 5). S-7: an applicant applies as themselves and lists
their own applications.
S-6 postings: create and close (recruiter), the board and posting detail (any signed-in user).
S-4: a recruiter reads an application's fit score and skill lists."""
from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from dataclasses import asdict
from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StrictStr

from jobsboard.applications import (
    AlreadyApplied,
    PostingNotOpen,
    applications_of,
    applied_at_of,
)
from jobsboard.applications import apply as apply_to_posting
from jobsboard.auth.models import Role
from jobsboard.auth.web import (
    CurrentUser,
    Forbidden,
    InvalidCredentials,
    NotSignedIn,
    Recruiter,
    SignedInUser,
    forbidden_response,
    invalid_credentials_response,
    not_signed_in_response,
    require_role,
)
from jobsboard.auth.web import router as auth_router
from jobsboard.db import postings as posting_store
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.scores import score_view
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


# --- S-7 apply (docs/design/S-7.md) ----------------------------------------------------------

Applicant = Annotated[SignedInUser, Depends(require_role(Role.APPLICANT))]


async def ignored_json_body(request: Request) -> None:
    """S-7 §4: the body may be absent or any JSON object, with or without a Content-Type; its
    content is ignored. Anything else is FastAPI's usual 422."""
    raw = await request.body()
    if not raw.strip():
        return
    try:
        value = json.loads(raw)
    except ValueError:
        raise RequestValidationError(
            [{"type": "json_invalid", "loc": ("body",), "msg": "JSON decode error", "input": {}}]
        ) from None
    if not isinstance(value, dict):
        raise RequestValidationError(
            [{"type": "dict_type", "loc": ("body",), "msg": "Input should be a JSON object", "input": value}]
        )


@app.exception_handler(AlreadyApplied)
def _already_applied(_: Request, exc: AlreadyApplied) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": {
        "error": "already_applied", "posting_id": exc.posting_id, "application_id": exc.application_id,
    }})


@app.exception_handler(PostingNotOpen)
def _posting_closed(_: Request, exc: PostingNotOpen) -> JSONResponse:
    return JSONResponse(
        status_code=409, content={"detail": {"error": "posting_closed", "posting_id": exc.posting_id}}
    )


@app.post("/postings/{posting_id}/applications", status_code=201)
def apply(
    posting_id: str,
    user: Applicant,
    now: Clock,
    _body: Annotated[None, Depends(ignored_json_body)],  # after sign-in and role (R7)
) -> dict:
    with transaction() as session:
        application = apply_to_posting(session, posting_id, user.id, now=now)
        return {**_to_json(application),
                "applied_at": applied_at_of(session, application.application_id).astimezone(UTC).isoformat()}


@app.get("/me/applications")
def my_applications(user: CurrentUser) -> dict:
    with transaction() as session:
        mine = applications_of(session, user.id)
    return {"applications": [
        {"application_id": a.application_id, "posting_id": a.posting_id, "posting_title": a.posting_title,
         "applied_at": a.applied_at.astimezone(UTC).isoformat()}
        for a in mine
    ]}


# --- S-4 fit score (docs/design/S-4.md) ------------------------------------------------------


@app.get("/applications/{application_id}")
def application_detail(application_id: str, _user: Recruiter) -> dict:
    """S-4 §4: an application with its fit score and skill lists; recruiter only (R7)."""
    with transaction() as session:
        row = session.get(ApplicationRow, application_id)
        if row is None:
            raise ApplicationNotFound(application_id)
        return {
            "application_id": row.application_id,
            "posting_id": row.posting_id,
            "applicant_id": row.applicant_id,
            "stage": row.stage,
            **score_view(session, application_id),
        }
