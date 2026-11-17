"""AG-1 Porter (intake): confirm the upload, record its type, move it to quarantine
(docs/design/AG-1.md §6). Refuses only an empty file; AG-2 decides everything else."""
from __future__ import annotations

import hashlib
import logging
import zipfile
from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel

from jobsboard.adapters.storage import ObjectNotFound, StorageError
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.db.documents import DocumentRow, get_document, mark_quarantined, mark_refused
from jobsboard.db.engine import transaction

log = logging.getLogger(__name__)

DetectedType = Literal["pdf", "docx", "ole", "jpeg", "png", "unknown"]
OLE_SIGNATURE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
CHUNK = 1024 * 1024


class IntakeInput(BaseModel):
    document_id: str


class StoredFile(BaseModel):
    document_id: str
    application_id: str
    storage_key: str
    sha256: str
    size: int
    detected_type: DetectedType


def detect_type(head: bytes, stream: Any) -> DetectedType:
    """R1: by content only. `head` is the first bytes; `stream` is a seekable binary file."""
    if head.startswith(b"%PDF-"):
        return "pdf"
    if head.startswith(OLE_SIGNATURE):
        return "ole"
    if head.startswith(b"\xff\xd8\xff"):  # S-14 R1
        return "jpeg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    stream.seek(0)
    if zipfile.is_zipfile(stream):
        stream.seek(0)
        try:
            with zipfile.ZipFile(stream) as z:
                names = set(z.namelist())  # the entry list only, never the contents
        except (zipfile.BadZipFile, OSError):
            return "unknown"
        if {"[Content_Types].xml", "word/document.xml"} <= names:
            return "docx"
    return "unknown"


def _quarantine_key(row: DocumentRow) -> str:
    return f"quarantine/{row.application_id}/{row.id}"


def _stored(row: DocumentRow) -> StoredFile:
    return StoredFile(document_id=row.id, application_id=row.application_id, storage_key=row.storage_key or "",
                      sha256=row.sha256, size=row.size, detected_type=row.detected_type or "unknown")


class IntakeAgent:
    name = "intake"

    def run(self, input: IntakeInput, ctx: AgentContext) -> AgentResult[StoredFile]:
        storage = ctx.storage
        if storage is None:
            return AgentResult[StoredFile](status=AgentStatus.RETRY, reason="no storage configured")
        with transaction() as s:
            row = get_document(s, input.document_id)
            if row is None:
                raise LookupError(f"document not found: {input.document_id}")
            s.expunge(row)

        # R5: a document past "received" keeps its outcome.
        if row.scan_status == "refused":
            return AgentResult[StoredFile](status=AgentStatus.REJECT, reason=row.refused_reason)
        if row.scan_status in ("quarantined", "clean"):
            return AgentResult[StoredFile](status=AgentStatus.OK, output=_stored(row))

        quarantine_key = _quarantine_key(row)
        source = row.upload_key
        if not storage.keys(source) and storage.keys(quarantine_key):
            source = quarantine_key  # R5: a crash after the move, before the row update

        # R3: re-read, recompute size and hash; R1: detect the type.
        try:
            digest, size = hashlib.sha256(), 0
            with storage.open(source) as f:
                head = f.read(8)
                f.seek(0)
                while chunk := f.read(CHUNK):
                    digest.update(chunk)
                    size += len(chunk)
                detected = detect_type(head, f) if size else "unknown"
        except ObjectNotFound:
            return AgentResult[StoredFile](status=AgentStatus.RETRY, reason="upload file missing")
        except (StorageError, OSError) as exc:
            return AgentResult[StoredFile](status=AgentStatus.RETRY, reason=f"storage error: {type(exc).__name__}")

        if (size, digest.hexdigest()) != (row.size, row.sha256):
            return AgentResult[StoredFile](status=AgentStatus.RETRY, reason="size or hash differs from the upload")

        now = datetime.now(UTC)
        if size == 0:  # R2, R6
            storage.delete(source)
            with transaction() as s:
                mark_refused(s, row.id, reason="empty", now=now, detected_type="unknown")
            log.info("intake refused document %s: empty", row.id)
            return AgentResult[StoredFile](status=AgentStatus.REJECT, reason="empty")

        if source != quarantine_key:  # R4: move first, then the row
            storage.move(source, quarantine_key)
        with transaction() as s:
            mark_quarantined(s, row.id, detected_type=detected, storage_key=quarantine_key)
        row.detected_type, row.storage_key = detected, quarantine_key
        log.info("intake quarantined document %s as %s", row.id, detected)
        return AgentResult[StoredFile](status=AgentStatus.OK, output=_stored(row))
