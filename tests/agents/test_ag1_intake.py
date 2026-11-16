"""Contract tests for AG-1 Porter (docs/design/AG-1.md §6), written before its code."""
from __future__ import annotations

import io

import pytest
from docx import Document

from jobsboard.agents.base import AgentStatus
from jobsboard.agents.intake import IntakeAgent, IntakeInput
from jobsboard.db.documents import get_document
from jobsboard.db.engine import transaction

OLE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 64
EICAR = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"


def _docx() -> bytes:
    buf = io.BytesIO()
    d = Document()
    d.add_paragraph("Java")
    d.save(buf)
    return buf.getvalue()


def _zip_without_document_xml() -> bytes:
    import zipfile

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
    return buf.getvalue()


def _row(document_id: str):
    with transaction() as s:
        return get_document(s, document_id)


def _run(ctx, document_id: str):
    return IntakeAgent().run(IntakeInput(document_id=document_id), ctx)


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        (b"%PDF-1.7\n%...", "pdf"),
        (_docx(), "docx"),
        (OLE, "ole"),
        (b"plain text resume", "unknown"),
        (EICAR, "unknown"),
        (b" %PDF-1.7", "unknown"),  # %PDF- must be at offset 0
        (_zip_without_document_xml(), "unknown"),
    ],
)
def test_detected_type_comes_from_content(ctx, received, content, expected):
    document_id = received(content, filename="resume.pdf")  # the name never matters
    result = _run(ctx, document_id)
    assert result.status is AgentStatus.OK
    assert result.output.detected_type == expected


def test_ok_moves_the_file_to_quarantine_and_updates_the_row(ctx, received):
    content = _docx()
    document_id = received(content)
    out = _run(ctx, document_id).output
    row = _row(document_id)

    assert out.storage_key == f"quarantine/{row.application_id}/{document_id}"
    assert (row.scan_status, row.storage_key, row.detected_type) == ("quarantined", out.storage_key, "docx")
    assert ctx.storage.keys(f"uploads/{row.application_id}/") == []
    with ctx.storage.open(out.storage_key) as f:
        assert f.read() == content  # byte-identical (R3)
    assert (out.size, out.sha256) == (row.size, row.sha256)


def test_an_empty_file_is_refused_and_deleted(ctx, received):
    document_id = received(b"")
    result = _run(ctx, document_id)
    row = _row(document_id)
    assert (result.status, result.reason, result.output) == (AgentStatus.REJECT, "empty", None)
    assert (row.scan_status, row.refused_reason) == ("refused", "empty")
    assert ctx.storage.keys(f"uploads/{row.application_id}/") == []


def test_a_hash_mismatch_is_retried(ctx, received):
    document_id = received(b"%PDF-1.7 original")
    row = _row(document_id)
    ctx.storage.put(row.upload_key, io.BytesIO(b"%PDF-1.7 changed!"))  # storage trouble
    result = _run(ctx, document_id)
    assert result.status is AgentStatus.RETRY
    assert _row(document_id).scan_status == "received"


def test_a_missing_upload_is_retried(ctx, received):
    document_id = received(b"%PDF-1.7 x")
    ctx.storage.delete(_row(document_id).upload_key)
    assert _run(ctx, document_id).status is AgentStatus.RETRY


def test_running_again_returns_the_stored_outcome(ctx, received):
    document_id = received(_docx())
    first = _run(ctx, document_id).output
    second = _run(ctx, document_id).output  # the upload is gone now; nothing is re-read
    assert second == first

    refused = received(b"")
    _run(ctx, refused)
    again = _run(ctx, refused)
    assert (again.status, again.reason) == (AgentStatus.REJECT, "empty")


def test_a_crash_between_move_and_update_is_finished(ctx, received):
    document_id = received(b"%PDF-1.7 resume")
    row = _row(document_id)
    quarantine_key = f"quarantine/{row.application_id}/{document_id}"
    ctx.storage.move(row.upload_key, quarantine_key)  # moved, but the row still says received

    result = _run(ctx, document_id)
    assert result.status is AgentStatus.OK
    assert (_row(document_id).scan_status, result.output.storage_key) == ("quarantined", quarantine_key)


def test_porter_never_refuses_by_type(ctx, received):
    result = _run(ctx, received(b"MZ\x90\x00 an exe named resume.pdf"))
    assert (result.status, result.output.detected_type) == (AgentStatus.OK, "unknown")  # AG-2 decides
