"""AG-9 Sweeper (erasure): delete every stored object and row for one application, leaving one
anonymous audit record (docs/design/AG-9.md §6). Logs give request ids, counts and exception types
only; never names, file names or storage paths."""
from __future__ import annotations

import logging
from datetime import UTC, datetime

from pydantic import BaseModel
from sqlalchemy import delete, func, select

from jobsboard.adapters.storage import StorageError
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.db.documents import ComplianceFindingRow, DocumentRow
from jobsboard.db.engine import transaction
from jobsboard.db.erasure import ErasureAuditRow, ErasureRequestRow
from jobsboard.db.models import ApplicationRow
from jobsboard.db.scores import ScoreRow
from jobsboard.db.skills import ApplicationSkillRow, SkillExtractionRow
from jobsboard.notifications import NotificationEventRow, NotificationRow, emit
from jobsboard.orchestrator.models import JobRow, WorkflowRunRow, WorkflowStepRow
from jobsboard.orchestrator.runner import cancel_runs_for_subject

log = logging.getLogger(__name__)
AREAS = ("uploads", "quarantine", "clean")


class ErasureInput(BaseModel):
    request_id: str


class ErasureReport(BaseModel):
    request_id: str
    rows_deleted: int
    objects_deleted: int
    jurisdiction: str
    seconds_taken: float


def _count(s, model, *where) -> int:
    return s.execute(select(func.count()).select_from(model).where(*where)).scalar_one()


class ErasureAgent:
    name = "erasure"

    def run(self, input: ErasureInput, ctx: AgentContext) -> AgentResult[ErasureReport]:
        def report(audit: ErasureAuditRow) -> AgentResult[ErasureReport]:
            return AgentResult[ErasureReport](status=AgentStatus.OK, output=ErasureReport(
                request_id=input.request_id, rows_deleted=audit.rows_deleted, objects_deleted=audit.objects_deleted,
                jurisdiction=audit.jurisdiction, seconds_taken=audit.seconds_taken))

        # (1) Read the request. R5: already done → the stored counts, nothing touched.
        with transaction() as s:
            request = s.get(ErasureRequestRow, input.request_id)
            if request is None:  # the Conductor's subject check makes this unreachable
                return AgentResult[ErasureReport](status=AgentStatus.RETRY, reason="subject missing")
            if request.status == "done":
                audit = s.execute(select(ErasureAuditRow).where(
                    ErasureAuditRow.request_id == input.request_id)).scalar_one()
                return report(audit)
            application_id = request.application_id
            document_ids = [d for (d,) in s.execute(select(DocumentRow.id).where(
                DocumentRow.application_id == application_id))]
        if ctx.storage is None:
            return AgentResult[ErasureReport](status=AgentStatus.RETRY, reason="no storage configured")

        # (2) Cancel the documents' unfinished runs (R3).
        for document_id in document_ids:
            cancel_runs_for_subject(document_id)

        # (3) Storage first (R1, D2).
        objects = 0
        try:
            for area in AREAS:
                objects += ctx.storage.delete_prefix(f"{area}/{application_id}/")
        except (StorageError, OSError) as exc:
            log.warning("erasure %s: storage error %s", input.request_id, type(exc).__name__)
            return AgentResult[ErasureReport](status=AgentStatus.RETRY,
                                              reason=f"storage error: {type(exc).__name__}")

        # (4) One transaction: lock, count, delete, audit, complete (R1, R7).
        with transaction() as s:
            request = s.get(ErasureRequestRow, input.request_id, with_for_update=True)
            if request.status == "done":  # another run finished meanwhile (R5)
                return report(s.execute(select(ErasureAuditRow).where(
                    ErasureAuditRow.request_id == input.request_id)).scalar_one())
            app = s.execute(select(ApplicationRow).where(ApplicationRow.application_id == application_id)
                            .with_for_update()).scalar_one_or_none()
            rows = 0
            if app is not None:
                document_ids = [d for (d,) in s.execute(select(DocumentRow.id).where(
                    DocumentRow.application_id == application_id))]
                run_ids = [r for (r,) in s.execute(select(WorkflowRunRow.id).where(
                    WorkflowRunRow.subject_id.in_(document_ids)))] if document_ids else []
                rows = (
                    len(run_ids)
                    + (_count(s, WorkflowStepRow, WorkflowStepRow.run_id.in_(run_ids)) if run_ids else 0)
                    + (_count(s, JobRow, JobRow.run_id.in_(run_ids)) if run_ids else 0)
                    + len(document_ids)
                    + (_count(s, ComplianceFindingRow, ComplianceFindingRow.document_id.in_(document_ids))
                       if document_ids else 0)
                    + _count(s, ApplicationSkillRow, ApplicationSkillRow.application_id == application_id)
                    + _count(s, SkillExtractionRow, SkillExtractionRow.application_id == application_id)
                    + _count(s, ScoreRow, ScoreRow.application_id == application_id)
                    + _count(s, NotificationEventRow, NotificationEventRow.application_id == application_id)
                    + _count(s, NotificationRow, NotificationRow.application_id == application_id)
                    + 1
                )
                if run_ids:
                    s.execute(delete(WorkflowRunRow).where(WorkflowRunRow.id.in_(run_ids)))
                s.delete(app)  # cascades to documents, findings, skills, extractions, scores
                s.flush()
            completed = datetime.now(UTC)
            audit = ErasureAuditRow(
                request_id=request.id, origin=request.origin, subject_hash=request.subject_hash,
                jurisdiction=request.jurisdiction, legal_entity=request.legal_entity,
                requested_at=request.requested_at, completed_at=completed,
                seconds_taken=(completed - request.requested_at).total_seconds(),
                rows_deleted=rows, objects_deleted=objects)
            s.add(audit)
            if request.requester_id is not None:  # S-5 D4 / AG-8 §4; none for retention
                emit(s, "erasure_done", user_id=request.requester_id, data={"request_id": request.id})
            request.status, request.completed_at, request.application_id = "done", completed, None
            request.requester_id = None
            s.flush()
            result = report(audit)
        log.info("erasure %s done: %d rows, %d objects", input.request_id, rows, objects)
        return result
