"""AG-2 Sentinel (security scan), docs/design/AG-2.md §6: R1 malware first, on every file; then
R2 unsupported type; then R3 to R5c (`jobsboard.agents.file_checks`); R6 refused bytes deleted;
R7 move to clean/ and re-hash; R8 idempotency."""
from __future__ import annotations

import hashlib
import logging
from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel

from jobsboard.adapters.clamav import ScannerUnavailable
from jobsboard.adapters.storage import ObjectNotFound, StorageError
from jobsboard.agents import file_checks
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.agents.intake import StoredFile
from jobsboard.db.documents import get_document, mark_clean, mark_refused
from jobsboard.db.engine import transaction

log = logging.getLogger(__name__)
CHUNK = 1024 * 1024


class ScanResult(BaseModel):
    document_id: str
    application_id: str
    storage_key: str
    sha256: str
    detected_type: Literal["pdf", "docx", "jpeg", "png"]
    engine_version: str


def _sha256(storage, key: str) -> str:
    digest = hashlib.sha256()
    with storage.open(key) as f:
        while chunk := f.read(CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


class SecurityScanAgent:
    name = "security_scan"

    def run(self, input: StoredFile, ctx: AgentContext) -> AgentResult[ScanResult]:
        storage, scanner = ctx.storage, ctx.scanner
        if storage is None or scanner is None:
            return AgentResult[ScanResult](status=AgentStatus.RETRY, reason="storage or scanner not configured")
        clean_key = f"clean/{input.application_id}/{input.document_id}"

        with transaction() as s:
            row = get_document(s, input.document_id)
            if row is None:
                raise LookupError(f"document not found: {input.document_id}")
            status, reason, engine = row.scan_status, row.refused_reason, row.scan_engine_version

        # R8: a decided document keeps its outcome.
        if status == "refused":
            return AgentResult[ScanResult](status=AgentStatus.REJECT, reason=reason)
        if status == "clean":
            if not storage.keys(clean_key):
                return AgentResult[ScanResult](status=AgentStatus.RETRY, reason="clean file missing")
            return self._ok(input, clean_key, engine or "")

        if storage.keys(clean_key) and not storage.keys(input.storage_key):
            return self._finish_clean(input, clean_key, engine or "", storage)  # crash after the move

        # R1: malware first, on every file.
        try:
            with storage.open(input.storage_key) as f:
                verdict = scanner.scan(f)
                f.seek(0)
                data = f.read()  # at most 10 MiB (A-12), for R3 to R5
        except ObjectNotFound:
            return AgentResult[ScanResult](status=AgentStatus.RETRY, reason="quarantined file missing")
        except ScannerUnavailable as exc:
            return AgentResult[ScanResult](status=AgentStatus.RETRY, reason=f"scanner unavailable: {exc}")
        except (StorageError, OSError) as exc:
            return AgentResult[ScanResult](status=AgentStatus.RETRY, reason=f"storage error: {type(exc).__name__}")

        if verdict.infected:
            return self._refuse(input, "malware", storage, signature=verdict.signature,
                                engine_version=verdict.engine_version)
        # R2: only PDF and DOCX (and "ole", which R3 refuses as encrypted).
        if input.detected_type == "unknown":
            return self._refuse(input, "unsupported_type", storage, engine_version=verdict.engine_version)
        # R3 encrypted, R4 corrupt, R5a zip bomb, R5b/R5c active content, in that order.
        reason = file_checks.check(data, input.detected_type)
        if reason is not None:
            return self._refuse(input, reason, storage, engine_version=verdict.engine_version)

        # R7: move to clean/, re-hash, then record.
        storage.move(input.storage_key, clean_key)
        return self._finish_clean(input, clean_key, verdict.engine_version, storage)

    def _finish_clean(self, input: StoredFile, clean_key: str, engine: str, storage) -> AgentResult[ScanResult]:
        if _sha256(storage, clean_key) != input.sha256:
            return AgentResult[ScanResult](status=AgentStatus.RETRY, reason="hash differs after the move")
        with transaction() as s:
            mark_clean(s, input.document_id, storage_key=clean_key, engine_version=engine, now=datetime.now(UTC))
        log.info("scan passed document %s", input.document_id)
        return self._ok(input, clean_key, engine)

    def _ok(self, input: StoredFile, clean_key: str, engine: str) -> AgentResult[ScanResult]:
        return AgentResult[ScanResult](status=AgentStatus.OK, output=ScanResult(
            document_id=input.document_id, application_id=input.application_id, storage_key=clean_key,
            sha256=input.sha256, detected_type=input.detected_type, engine_version=engine))

    def _refuse(self, input: StoredFile, reason: str, storage, *, signature: str | None = None,
                engine_version: str | None = None) -> AgentResult[ScanResult]:
        storage.delete(input.storage_key)  # R6: refused bytes go at once
        with transaction() as s:
            mark_refused(s, input.document_id, reason=reason, now=datetime.now(UTC), signature=signature,
                         engine_version=engine_version)
        log.info("scan refused document %s: %s %s", input.document_id, reason, signature or "")
        return AgentResult[ScanResult](status=AgentStatus.REJECT, reason=reason)
