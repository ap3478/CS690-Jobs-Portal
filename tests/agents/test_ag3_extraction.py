"""Contract tests for AG-3 Scribe (docs/design/AG-3.md §6), written before its code. PDF and DOCX
fixtures are made here at test time."""
from __future__ import annotations

import io
import uuid

import pytest
from docx import Document

from jobsboard.agents.base import AgentStatus
from jobsboard.agents.extraction import ExtractionAgent, normalize_text
from jobsboard.agents.security_scan import ScanResult
from jobsboard.db.documents import get_document, mark_clean
from jobsboard.db.engine import transaction


def make_pdf(pages: list[str]) -> bytes:
    """A minimal valid PDF with one line of Helvetica text per page (empty string: no text)."""
    objects: list[bytes] = []
    kids = " ".join(f"{3 + 2 * i} 0 R" for i in range(len(pages)))
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode())
    font = 3 + 2 * len(pages)
    for i, text in enumerate(pages):
        content = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode() if text else b""
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {4 + 2 * i} 0 R "
            f"/Resources << /Font << /F1 {font} 0 R >> >> >>".encode()
        )
        objects.append(b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    out = io.BytesIO()
    out.write(b"%PDF-1.4\n")
    offsets = []
    for n, body in enumerate(objects, start=1):
        offsets.append(out.tell())
        out.write(f"{n} 0 obj\n".encode() + body + b"\nendobj\n")
    xref = out.tell()
    out.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for off in offsets:
        out.write(f"{off:010d} 00000 n \n".encode())
    out.write(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return out.getvalue()


def make_docx(build) -> bytes:
    doc = Document()
    build(doc)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture
def clean_doc(ctx, new_application):
    """`clean_doc(content, detected_type)` -> a ScanResult for a document already in `clean/`."""

    def _clean(content: bytes, detected_type: str) -> ScanResult:
        import hashlib
        from datetime import UTC, datetime

        from jobsboard.db.documents import create_document

        _, application_id = new_application()
        document_id = uuid.uuid4().hex
        key = f"clean/{application_id}/{document_id}"
        ctx.storage.put(key, io.BytesIO(content))
        now = datetime.now(UTC)
        with transaction() as s:
            create_document(s, document_id=document_id, application_id=application_id, filename="r",
                            declared_content_type=None, upload_key=f"uploads/{application_id}/{document_id}",
                            size=len(content), sha256=hashlib.sha256(content).hexdigest(), uploaded_at=now)
            mark_clean(s, document_id, storage_key=key, engine_version="fake", now=now)
        return ScanResult(document_id=document_id, application_id=application_id, storage_key=key,
                          sha256=hashlib.sha256(content).hexdigest(), detected_type=detected_type,
                          engine_version="fake")

    return _clean


def _run(ctx, scan: ScanResult):
    return ExtractionAgent().run(scan, ctx)


# --- R4 normalization -------------------------------------------------------------------------


def test_normalization_steps():
    raw = "  Caf\u00e9\u0301  Java\u00a0\u00a0Kubernetes \u200b\n\n\n\nPost\u00adgreSQL\tand\x07SQL  \n "
    # \u00e9 followed by a combining acute does not compose further under NFC: both stay.
    assert normalize_text(raw) == "Caf\u00e9\u0301 Java Kubernetes\n\nPostgreSQL and SQL"
    assert normalize_text("e\u0301") == "\u00e9"  # NFC composes e + combining acute
    assert normalize_text("\ufb01le") == "\ufb01le"  # the fi ligature stays (NFC, not NFKC)
    assert normalize_text(" \n \t ") == ""


# --- R6 PDF -----------------------------------------------------------------------------------


def test_pdf_pages_are_joined_by_an_empty_line_and_counted(ctx, clean_doc):
    result = _run(ctx, clean_doc(make_pdf(["Java developer", "Kubernetes and SQL"]), "pdf"))
    assert result.status is AgentStatus.OK
    assert result.output.text == "Java developer\n\nKubernetes and SQL"
    assert (result.output.method, result.output.pages) == ("pdf", 2)


def test_a_pdf_without_text_needs_review(ctx, clean_doc):
    result = _run(ctx, clean_doc(make_pdf(["", ""]), "pdf"))
    assert (result.status, result.reason, result.output) == (AgentStatus.NEEDS_REVIEW, "no_text", None)


def test_a_damaged_file_is_refused(ctx, clean_doc):
    result = _run(ctx, clean_doc(b"%PDF-1.4 this is not really a pdf", "pdf"))
    assert (result.status, result.reason) == (AgentStatus.REJECT, "corrupt")
    result = _run(ctx, clean_doc(b"PK\x03\x04 broken zip", "docx"))
    assert (result.status, result.reason) == (AgentStatus.REJECT, "corrupt")


# --- R7 DOCX ----------------------------------------------------------------------------------


def test_docx_body_and_tables_in_document_order(ctx, clean_doc):
    def build(doc):
        doc.add_paragraph("Skills")
        t = doc.add_table(rows=2, cols=2)
        t.cell(0, 0).text, t.cell(0, 1).text = "Java", "8 years"
        t.cell(1, 0).text, t.cell(1, 1).text = "SQL", "5 years"
        doc.add_paragraph("References on request")

    result = _run(ctx, clean_doc(make_docx(build), "docx"))
    assert result.output.text == "Skills\nJava | 8 years\nSQL | 5 years\nReferences on request"
    assert result.output.method == "docx"


def test_merged_cells_are_taken_once(ctx, clean_doc):
    def build(doc):
        t = doc.add_table(rows=1, cols=3)
        merged = t.cell(0, 0).merge(t.cell(0, 1))
        merged.text = "Java"
        t.cell(0, 2).text = "Expert"

    assert _run(ctx, clean_doc(make_docx(build), "docx")).output.text == "Java | Expert"


def test_nested_tables_are_included_in_place(ctx, clean_doc):
    def build(doc):
        outer = doc.add_table(rows=1, cols=2)
        outer.cell(0, 0).text = "Languages"
        inner = outer.cell(0, 1).add_table(rows=1, cols=2)
        inner.cell(0, 0).text, inner.cell(0, 1).text = "Java", "Go"

    text = _run(ctx, clean_doc(make_docx(build), "docx")).output.text
    assert text.startswith("Languages | ")
    assert "Java" in text and "Go" in text


def test_headers_before_and_footers_after_each_distinct_text_once(ctx, clean_doc):
    def build(doc):
        doc.sections[0].header.paragraphs[0].text = "Alex Applicant - alex@example.com"
        doc.sections[0].footer.paragraphs[0].text = "Page footer"
        doc.add_paragraph("Body text")
        doc.add_section()  # second section: linked to the previous header, so not repeated
        doc.add_paragraph("More body")

    text = _run(ctx, clean_doc(make_docx(build), "docx")).output.text
    # add_section() inserts an empty paragraph (the section break), kept as one empty line (R4).
    assert text == "Alex Applicant - alex@example.com\nBody text\n\nMore body\nPage footer"


def test_docx_pages_come_from_app_xml_or_default_to_one(ctx, clean_doc):
    assert _run(ctx, clean_doc(make_docx(lambda d: d.add_paragraph("x")), "docx")).output.pages >= 1


def test_an_empty_docx_needs_review(ctx, clean_doc):
    result = _run(ctx, clean_doc(make_docx(lambda d: None), "docx"))
    assert (result.status, result.reason) == (AgentStatus.NEEDS_REVIEW, "no_text")


# --- R1 clean only, R5 idempotent, §5 data ------------------------------------------------------


def test_only_clean_files_are_read(ctx, clean_doc):
    scan = clean_doc(make_pdf(["x"]), "pdf")
    with pytest.raises(ValueError):
        _run(ctx, scan.model_copy(update={"storage_key": scan.storage_key.replace("clean/", "quarantine/", 1)}))


def test_a_missing_file_is_retried(ctx, clean_doc):
    scan = clean_doc(make_pdf(["x"]), "pdf")
    ctx.storage.delete(scan.storage_key)
    assert _run(ctx, scan).status is AgentStatus.RETRY


def test_text_is_saved_and_a_second_run_returns_it_without_reading(ctx, clean_doc):
    scan = clean_doc(make_pdf(["Java developer"]), "pdf")
    first = _run(ctx, scan)
    with transaction() as s:
        row = get_document(s, scan.document_id)
        assert (row.extracted_text, row.extraction_method, row.pages) == ("Java developer", "pdf", 1)
    ctx.storage.delete(scan.storage_key)  # a second run must not need the file
    assert _run(ctx, scan).output == first.output
