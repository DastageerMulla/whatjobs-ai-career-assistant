from __future__ import annotations

from io import BytesIO

import pytest
from docx import Document
from werkzeug.datastructures import FileStorage

from whatjobs_features.errors import AppError
from whatjobs_features.integrations.resume_parser import ResumeParser


def make_text_pdf(text: str) -> bytes:
    safe_text = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 72 720 Td ({safe_text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>"
        ),
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    trailer = (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_offset}\n%%EOF"
    )
    pdf.extend(trailer.encode())
    return bytes(pdf)


def test_extracts_pdf_resume_text():
    uploaded = FileStorage(
        stream=BytesIO(make_text_pdf("Python software engineer resume")),
        filename="resume.pdf",
    )
    text, metadata = ResumeParser(5 * 1024 * 1024).extract(uploaded)
    assert "Python software engineer" in text
    assert metadata["type"] == "pdf"


def test_extracts_docx_resume_text():
    document = Document()
    document.add_paragraph("Customer support and CRM experience")
    content = BytesIO()
    document.save(content)
    content.seek(0)
    uploaded = FileStorage(stream=content, filename="resume.docx")
    text, metadata = ResumeParser(5 * 1024 * 1024).extract(uploaded)
    assert "Customer support" in text
    assert metadata["type"] == "docx"


def test_rejects_legacy_doc_file():
    uploaded = FileStorage(stream=BytesIO(b"legacy"), filename="resume.doc")
    with pytest.raises(AppError) as error:
        ResumeParser(5 * 1024 * 1024).extract(uploaded)
    assert error.value.code == "unsupported_resume_type"
