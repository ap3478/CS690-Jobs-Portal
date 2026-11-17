"""Contract tests for AG-2 Sentinel (docs/design/AG-2.md §6), written before the code for R3 to R5.
Every file is made here at test time."""
from __future__ import annotations

import io
import zipfile

import pytest
from docx import Document
from pypdf import PdfWriter
from pypdf.generic import (
    ArrayObject,
    DictionaryObject,
    NameObject,
    TextStringObject,
)

from jobsboard.adapters.clamav import EICAR
from jobsboard.agents import file_checks
from jobsboard.agents.base import AgentStatus
from jobsboard.agents.intake import IntakeAgent, IntakeInput
from jobsboard.agents.security_scan import SecurityScanAgent
from jobsboard.db.documents import get_document
from jobsboard.db.engine import transaction

# --- file builders ------------------------------------------------------------------------------


def docx(text: str = "Java and SQL", extra: dict[str, bytes] | None = None,
         replace: dict[str, bytes] | None = None, stored: bool = False) -> bytes:
    """A real DOCX, with entries added or replaced. `stored=True` keeps added entries uncompressed
    (the EICAR-aware fake scanner reads raw bytes; real ClamAV unpacks ZIPs itself)."""
    buf = io.BytesIO()
    d = Document()
    d.add_paragraph(text)
    d.save(buf)
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(buf.getvalue())) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = (replace or {}).get(item.filename, src.read(item.filename))
            dst.writestr(item, data)
        for name, data in (extra or {}).items():
            dst.writestr(name, data, compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED)
    return out.getvalue()


def _rels(*relationships: str) -> bytes:
    body = "".join(relationships)
    return (b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + body.encode() + b"</Relationships>")


R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def docx_with_document_rels(*relationships: str) -> bytes:
    base = (f'<Relationship Id="rIdStyles" Type="{R}/styles" Target="styles.xml"/>',)
    return docx(replace={"word/_rels/document.xml.rels": _rels(*base, *relationships)})


def docx_with_content_type(content_type: str) -> bytes:
    with zipfile.ZipFile(io.BytesIO(docx())) as z:
        types = z.read("[Content_Types].xml").decode()
    marker = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
    assert marker in types
    return docx(replace={"[Content_Types].xml": types.replace(marker, content_type).encode()})


def pdf(modify=None) -> bytes:
    w = PdfWriter()
    page = w.add_blank_page(612, 792)
    if modify:
        modify(w, page)
    buf = io.BytesIO()
    w.write(buf)
    return buf.getvalue()


def action(kind: str, **extra) -> DictionaryObject:
    d = DictionaryObject({NameObject("/S"): NameObject(kind)})
    for k, v in extra.items():
        d[NameObject(f"/{k}")] = v
    return d


def js() -> DictionaryObject:
    return action("/JavaScript", JS=TextStringObject("app.alert(1)"))


def annotation(subtype: str, **extra) -> DictionaryObject:
    d = DictionaryObject({NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject(subtype),
                          NameObject("/Rect"): ArrayObject([])})
    for k, v in extra.items():
        d[NameObject(f"/{k}")] = v
    return d


def raw_pdf_with_open_action(action_text: str) -> bytes:
    """A hand-written PDF, so the action can use a hex-escaped name such as /J#61vaScript."""
    objects = [
        f"<< /Type /Catalog /Pages 2 0 R /OpenAction << /S {action_text} /JS (app.alert(1)) >> >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >>",
    ]
    out, offsets = io.BytesIO(), []
    out.write(b"%PDF-1.4\n")
    for n, body in enumerate(objects, start=1):
        offsets.append(out.tell())
        out.write(f"{n} 0 obj\n{body}\nendobj\n".encode())
    xref = out.tell()
    out.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for off in offsets:
        out.write(f"{off:010d} 00000 n \n".encode())
    out.write(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return out.getvalue()


def pdf_with_text(text: str) -> bytes:
    content = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offsets = io.BytesIO(), []
    out.write(b"%PDF-1.4\n")
    for n, body in enumerate(objects, start=1):
        offsets.append(out.tell())
        out.write(f"{n} 0 obj\n".encode() + body + b"\nendobj\n")
    xref = out.tell()
    out.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for off in offsets:
        out.write(f"{off:010d} 00000 n \n".encode())
    out.write(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return out.getvalue()


def _names(w: PdfWriter, tree: str, value) -> None:
    w._root_object[NameObject("/Names")] = DictionaryObject({
        NameObject(tree): DictionaryObject({NameObject("/Names"): ArrayObject([TextStringObject("x"), value])})})


def _annots(page, *annots: DictionaryObject) -> None:
    page[NameObject("/Annots")] = ArrayObject(list(annots))


def check(data: bytes, kind: str) -> str | None:
    return file_checks.check(data, kind)


# --- R3 encrypted, R4 corrupt -------------------------------------------------------------------


def test_password_protected_office_files_and_pdfs_are_encrypted():
    assert check(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 512, "ole") == "encrypted"

    def encrypt(w, page):
        w.encrypt("secret", algorithm="RC4-128")

    assert check(pdf(encrypt), "pdf") == "encrypted"


def test_damaged_files_are_corrupt():
    assert check(b"%PDF-1.4 nothing else", "pdf") == "corrupt"
    assert check(b"PK\x03\x04 not really a zip", "docx") == "corrupt"
    broken = bytearray(docx())
    broken[len(broken) // 2: len(broken) // 2 + 40] = b"\x00" * 40  # damage the compressed data
    assert check(bytes(broken), "docx") == "corrupt"


def test_xml_with_a_doctype_is_corrupt():
    evil = b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa">]><Types/>'
    assert check(docx(replace={"[Content_Types].xml": evil}), "docx") == "corrupt"


# --- R5a zip bomb -------------------------------------------------------------------------------


def test_a_high_ratio_is_a_zip_bomb():
    # 8 MiB of zeros against a DOCX of about 45 KB: more than 100 times its size on disk.
    assert check(docx(extra={"word/media/zeros.bin": b"\x00" * (8 * 1024 * 1024)}), "docx") == "zip_bomb"


def test_the_total_cap_is_a_zip_bomb(monkeypatch):
    monkeypatch.setattr(file_checks, "MAX_UNCOMPRESSED", 200_000)
    monkeypatch.setattr(file_checks, "MAX_RATIO", 10_000)
    assert check(docx(extra={"word/media/a.png": bytes(range(256)) * 1000}), "docx") == "zip_bomb"


def test_too_many_entries_is_a_zip_bomb():
    extra = {f"word/media/f{i}.xml": b"<x/>" for i in range(10_001)}
    assert check(docx(extra=extra), "docx") == "zip_bomb"


# --- R5b DOCX active content ---------------------------------------------------------------------


@pytest.mark.parametrize(
    "data",
    [
        docx(extra={"word/vbaProject.bin": b"\xd0\xcf\x11\xe0 macro"}),
        docx_with_content_type("application/vnd.ms-word.document.macroEnabled.main+xml"),  # renamed .docm
        docx_with_content_type("application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml"),
        docx(extra={"word/activeX/activeX1.xml": b"<ax/>"}),
        docx(extra={"word/embeddings/oleObject1.bin": b"\xd0\xcf\x11\xe0"}),
        docx(extra={"word/embeddings/Microsoft_Excel_Sheet.xlsx": b"PK"}),
        docx_with_document_rels(f'<Relationship Id="rId9" Type="{R}/aFChunk" Target="chunk.mht"/>'),
        docx_with_document_rels(
            f'<Relationship Id="rId9" Type="{R}/attachedTemplate" Target="http://evil.example/t.dotm" '
            'TargetMode="External"/>'),
        docx_with_document_rels(
            f'<Relationship Id="rId9" Type="{R}/oleObject" Target="http://evil.example/o" TargetMode="External"/>'),
        docx_with_document_rels(
            f'<Relationship Id="rId9" Type="{R}/subDocument" Target="file:///x.docx" TargetMode="External"/>'),
    ],
    ids=["vba", "macro-content-type", "template", "activex", "ole-bin", "embedded-xlsx", "altchunk",
         "external-template", "external-ole", "external-subdocument"],
)
def test_docx_active_content_is_refused(data):
    assert check(data, "docx") == "active_content"


def test_printer_settings_and_external_hyperlinks_are_allowed():
    assert check(docx(extra={"word/printerSettings/printerSettings1.bin": b"\x00\x01printer"}), "docx") is None
    link = f'<Relationship Id="rId9" Type="{R}/hyperlink" Target="https://example.com" TargetMode="External"/>'
    assert check(docx_with_document_rels(link), "docx") is None
    assert check(docx(), "docx") is None


# --- R5c PDF active content ----------------------------------------------------------------------


def _open_action(value):
    def modify(w, page):
        w._root_object[NameObject("/OpenAction")] = value
    return modify


@pytest.mark.parametrize(
    "modify",
    [
        lambda w, page: _names(w, "/JavaScript", js()),
        lambda w, page: _names(w, "/EmbeddedFiles", DictionaryObject()),
        _open_action(js()),
        _open_action(action("/Launch", F=TextStringObject("calc.exe"))),
        _open_action(action("/GoTo", D=ArrayObject([]), Next=js())),  # a script chained after a GoTo
        lambda w, page: w._root_object.__setitem__(NameObject("/AA"), DictionaryObject({NameObject("/WC"): js()})),
        lambda w, page: page.__setitem__(NameObject("/AA"), DictionaryObject({NameObject("/O"): js()})),
        lambda w, page: _annots(page, annotation("/Link", A=js())),
        lambda w, page: _annots(page, annotation("/Widget", AA=DictionaryObject({NameObject("/E"): js()}))),
        lambda w, page: _annots(page, annotation("/FileAttachment")),
        lambda w, page: _annots(page, annotation("/RichMedia")),
        lambda w, page: w._root_object.__setitem__(NameObject("/AcroForm"), DictionaryObject(
            {NameObject("/Fields"): ArrayObject([]), NameObject("/XFA"): TextStringObject("<xdp/>")})),
    ],
    ids=["names-js", "embedded-files", "openaction-js", "openaction-launch", "chained-next", "catalog-aa",
         "page-aa", "link-js", "widget-aa", "file-attachment", "richmedia", "xfa"],
)
def test_pdf_active_content_is_refused(modify):
    assert check(pdf(modify), "pdf") == "active_content"


def test_hex_escaped_names_are_decoded():
    assert check(raw_pdf_with_open_action("/J#61vaScript"), "pdf") == "active_content"


def test_goto_uri_submitform_and_the_word_javascript_pass():
    assert check(pdf(_open_action(action("/GoTo", D=ArrayObject([])))), "pdf") is None
    assert check(pdf(lambda w, page: _annots(page, annotation("/Link", A=action(
        "/URI", URI=TextStringObject("https://example.com"))))), "pdf") is None
    assert check(pdf(lambda w, page: _annots(page, annotation("/Widget", A=action(
        "/SubmitForm", F=TextStringObject("https://example.com"))))), "pdf") is None
    assert check(pdf_with_text("I write JavaScript and Java"), "pdf") is None
    assert check(pdf(), "pdf") is None


# --- the agent: order of checks, deletion, idempotency -------------------------------------------


def _through_sentinel(ctx, received, content: bytes):
    document_id = received(content)
    stored = IntakeAgent().run(IntakeInput(document_id=document_id), ctx).output
    return document_id, stored, SecurityScanAgent().run(stored, ctx)


def test_malware_is_checked_first(ctx, received):
    macro_with_eicar = docx(extra={"word/vbaProject.bin": EICAR}, stored=True)
    _, _, result = _through_sentinel(ctx, received, macro_with_eicar)
    assert (result.status, result.reason) == (AgentStatus.REJECT, "malware")


def test_ole_files_are_refused_as_encrypted_not_unsupported(ctx, received):
    _, _, result = _through_sentinel(ctx, received, b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 512)
    assert (result.status, result.reason) == (AgentStatus.REJECT, "encrypted")


def test_a_refused_file_is_deleted_and_the_reason_is_kept(ctx, received):
    document_id, stored, result = _through_sentinel(ctx, received, docx(extra={"word/vbaProject.bin": b"x"}))
    assert (result.status, result.reason) == (AgentStatus.REJECT, "active_content")
    assert ctx.storage.keys(stored.storage_key) == []
    with transaction() as s:
        row = get_document(s, document_id)
        assert (row.scan_status, row.refused_reason, row.storage_key) == ("refused", "active_content", None)
    again = SecurityScanAgent().run(stored, ctx)  # R8
    assert (again.status, again.reason) == (AgentStatus.REJECT, "active_content")


def test_a_clean_docx_still_passes(ctx, received):
    _, _, result = _through_sentinel(ctx, received, docx())
    assert result.status is AgentStatus.OK
    assert result.output.storage_key.startswith("clean/")


# --- R5d images (S-14 R2, D3), added by the S-14 build --------------------------------------------


def _image(fmt: str, size=(40, 30), **save) -> bytes:
    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", size, (255, 255, 255)).save(buf, fmt, **save)
    return buf.getvalue()


def test_a_clean_jpeg_and_png_pass():
    assert file_checks.check(_image("JPEG"), "jpeg") is None
    assert file_checks.check(_image("PNG"), "png") is None


def test_an_image_over_40_megapixels_is_too_large():
    from PIL import Image

    buf = io.BytesIO()
    Image.new("1", (8000, 5001)).save(buf, "PNG")  # 40,008,000 pixels, tiny on disk
    assert file_checks.check(buf.getvalue(), "png") == "image_too_large"


def test_an_image_over_twice_the_limit_is_too_large_not_corrupt():
    from PIL import Image

    buf = io.BytesIO()
    Image.new("1", (9000, 9000)).save(buf, "PNG")  # 81,000,000: Pillow refuses it while opening
    assert file_checks.check(buf.getvalue(), "png") == "image_too_large"


def test_exactly_40_megapixels_passes():
    from PIL import Image

    buf = io.BytesIO()
    Image.new("1", (8000, 5000)).save(buf, "PNG")  # 40,000,000
    assert file_checks.check(buf.getvalue(), "png") is None


def test_an_animated_png_is_unsupported():
    from PIL import Image

    frames = [Image.new("RGB", (20, 20), c) for c in ("red", "blue")]
    buf = io.BytesIO()
    frames[0].save(buf, "PNG", save_all=True, append_images=frames[1:])
    assert file_checks.check(buf.getvalue(), "png") == "unsupported_type"


@pytest.mark.parametrize(("data", "kind"), [
    (_image("JPEG", (400, 300))[:300], "jpeg"),  # truncated
    (_image("PNG"), "jpeg"),  # Porter said jpeg, Pillow reads PNG
    (b"\xff\xd8\xff" + b"not really a jpeg" * 10, "jpeg"),
    (b"\x89PNG\r\n\x1a\n" + b"\x00" * 50, "png"),
])
def test_broken_or_mismatched_images_are_corrupt(data, kind):
    assert file_checks.check(data, kind) == "corrupt"
