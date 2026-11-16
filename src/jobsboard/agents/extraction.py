"""AG-3 Scribe (extraction): plain text from a clean PDF or DOCX (docs/design/AG-3.md §6).
The text is personal data: it is never logged or put in an error message."""
from __future__ import annotations

import io
import logging
import re
import unicodedata
import zipfile
from datetime import UTC, datetime
from typing import Literal

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from pydantic import BaseModel
from pypdf import PdfReader

from jobsboard.adapters.storage import ObjectNotFound, StorageError
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.agents.security_scan import ScanResult
from jobsboard.db.documents import get_document, save_extraction
from jobsboard.db.engine import transaction

log = logging.getLogger(__name__)

_DELETE = dict.fromkeys(map(ord, "​‌‍﻿­"))
_SPACES = re.compile(r"\s+")
_PAGES = re.compile(rb"<Pages>\s*(\d+)\s*</Pages>")


class ExtractedText(BaseModel):
    document_id: str
    text: str
    method: Literal["pdf", "docx"]
    pages: int


def normalize_text(raw: str) -> str:
    """R4, in order: NFC; delete zero-width characters and soft hyphens; other control characters
    except line breaks become spaces; within each line, whitespace runs become one space and the
    line is stripped; two or more empty lines become one; the whole text is stripped."""
    text = unicodedata.normalize("NFC", raw).translate(_DELETE)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(" " if unicodedata.category(c) == "Cc" and c != "\n" else c for c in text)
    lines = [_SPACES.sub(" ", line).strip() for line in text.split("\n")]
    out: list[str] = []
    for line in lines:
        if line == "" and out and out[-1] == "":
            continue
        out.append(line)
    return "\n".join(out).strip()


# --- R6 PDF -----------------------------------------------------------------------------------


def _pdf_text(data: bytes) -> tuple[str, int]:
    reader = PdfReader(io.BytesIO(data))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages), len(reader.pages)


# --- R7 DOCX ----------------------------------------------------------------------------------


def _cell_text(cell) -> str:
    parts: list[str] = []
    for child in cell._tc.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            parts.append(Paragraph(child, cell).text)
        elif tag == "tbl":
            parts.append(" ".join(_table_lines(Table(child, cell))))  # a nested table, in place
    return " ".join(p for p in parts if p.strip())


def _table_lines(table: Table) -> list[str]:
    lines: list[str] = []
    for row in table.rows:
        seen: set[int] = set()
        cells: list[str] = []
        for cell in row.cells:
            if id(cell._tc) in seen:  # a merged cell python-docx repeats in the row
                continue
            seen.add(id(cell._tc))
            cells.append(_cell_text(cell))
        lines.append(" | ".join(cells))
    return lines


def _body_lines(doc) -> list[str]:
    lines: list[str] = []
    for child in doc.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            lines.append(Paragraph(child, doc).text)
        elif tag == "tbl":
            lines.extend(_table_lines(Table(child, doc)))
    return lines


def _header_footer_lines(doc, attr: str) -> list[str]:
    """Every section's default, first-page and even-page header (or footer), each distinct text once."""
    texts: list[str] = []
    for section in doc.sections:
        for part in (getattr(section, attr), getattr(section, f"first_page_{attr}"),
                     getattr(section, f"even_page_{attr}")):
            if part.is_linked_to_previous:
                continue
            text = "\n".join(p.text for p in part.paragraphs).strip()
            if text and text not in texts:
                texts.append(text)
    return texts


def _docx_text(data: bytes) -> tuple[str, int]:
    doc = Document(io.BytesIO(data))
    lines = _header_footer_lines(doc, "header") + _body_lines(doc) + _header_footer_lines(doc, "footer")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        try:
            match = _PAGES.search(z.read("docProps/app.xml"))
        except KeyError:
            match = None
    return "\n".join(lines), int(match.group(1)) if match else 1


# --- the agent --------------------------------------------------------------------------------


class ExtractionAgent:
    name = "extraction"

    def run(self, input: ScanResult, ctx: AgentContext) -> AgentResult[ExtractedText]:
        if not input.storage_key.startswith("clean/"):  # R1: a bug, never a normal outcome
            raise ValueError(f"extraction reads only clean/ files, got {input.storage_key!r}")
        storage = ctx.storage
        if storage is None:
            return AgentResult[ExtractedText](status=AgentStatus.RETRY, reason="no storage configured")

        with transaction() as s:  # R5: already extracted
            row = get_document(s, input.document_id)
            if row is not None and row.extracted_text is not None:
                return AgentResult[ExtractedText](status=AgentStatus.OK, output=ExtractedText(
                    document_id=row.id, text=row.extracted_text, method=row.extraction_method or input.detected_type,
                    pages=row.pages or 0))

        try:
            with storage.open(input.storage_key) as f:
                data = f.read()
        except ObjectNotFound:
            return AgentResult[ExtractedText](status=AgentStatus.RETRY, reason="clean file missing")
        except (StorageError, OSError) as exc:
            return AgentResult[ExtractedText](status=AgentStatus.RETRY, reason=f"storage error: {type(exc).__name__}")

        try:
            raw, pages = _pdf_text(data) if input.detected_type == "pdf" else _docx_text(data)
        except Exception as exc:  # noqa: BLE001 - R3: any reader failure means a damaged file
            log.info("extraction refused document %s: corrupt (%s)", input.document_id, type(exc).__name__)
            return AgentResult[ExtractedText](status=AgentStatus.REJECT, reason="corrupt")

        text = normalize_text(raw)
        if not text:  # R2
            return AgentResult[ExtractedText](status=AgentStatus.NEEDS_REVIEW, reason="no_text")
        with transaction() as s:
            save_extraction(s, input.document_id, text=text, method=input.detected_type, pages=pages,
                            now=datetime.now(UTC))
        log.info("extraction done for document %s: %d pages", input.document_id, pages)
        return AgentResult[ExtractedText](status=AgentStatus.OK, output=ExtractedText(
            document_id=input.document_id, text=text, method=input.detected_type, pages=pages))
