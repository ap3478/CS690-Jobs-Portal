"""AG-8 Herald (notification): write the in-app notifications for one event (docs/design/AG-8.md
§6). The applicant's current manager is never a recipient (S-5 R1). Logs give counts only."""
from __future__ import annotations

import logging

from pydantic import BaseModel
from sqlalchemy.dialects.postgresql import insert

from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.auth.models import UserRow
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import PostingRow
from jobsboard.notifications import NotificationEventRow, NotificationRow, text_for

log = logging.getLogger(__name__)


class NotificationInput(BaseModel):
    event_id: str


class Notified(BaseModel):
    event_id: str
    recipients: int


class NotificationAgent:
    name = "notification"

    def run(self, input: NotificationInput, ctx: AgentContext) -> AgentResult[Notified]:
        with transaction() as s:
            event = s.get(NotificationEventRow, input.event_id)
            if event is None:  # R5: unreachable through the Conductor (R6 cancels first)
                return AgentResult[Notified](status=AgentStatus.RETRY, reason="subject missing")
            recipients: list[str] = []
            if event.application_id is not None:
                application = s.get(ApplicationRow, event.application_id)
                if application is None:
                    return AgentResult[Notified](status=AgentStatus.RETRY, reason="subject missing")
                if event.kind in ("applied", "file_refused", "stage_changed"):  # R1
                    recipients = [application.applicant_id]
                elif event.kind == "new_application":
                    recipients = [s.get(PostingRow, application.posting_id).created_by]
                manager_id = s.get(UserRow, application.applicant_id).manager_id  # R2, read now
                recipients = [r for r in recipients if r != manager_id]
            elif event.user_id is not None:  # erasure_done: the requester
                recipients = [event.user_id]
            text = text_for(event.kind, event.data)
            for user_id in recipients:  # R4: one per (event, user)
                s.execute(insert(NotificationRow).values(
                    event_id=event.id, user_id=user_id, application_id=event.application_id, kind=event.kind,
                    text=text).on_conflict_do_nothing(index_elements=["event_id", "user_id"]))
        log.info("notification event %s (%s): %d recipients", input.event_id, event.kind, len(recipients))
        return AgentResult[Notified](status=AgentStatus.OK,
                                     output=Notified(event_id=input.event_id, recipients=len(recipients)))
