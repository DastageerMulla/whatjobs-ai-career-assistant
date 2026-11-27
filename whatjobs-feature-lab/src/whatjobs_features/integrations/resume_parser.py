from __future__ import annotations

from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader
from werkzeug.datastructures import FileStorage

from ..errors import AppError


class ResumeParser:
    allowed_extensions = {".pdf", ".docx", ".txt"}

    def __init__(self, max_bytes: int, max_characters: int = 50_000):
        self.max_bytes = max_bytes
        self.max_characters = max_characters

    def extract(self, uploaded_file: FileStorage) -> tuple[str, dict]:
        filename = uploaded_file.filename or ""
        extension = Path(filename).suffix.casefold()
        if extension not in self.allowed_extensions:
            raise AppError(
                "Unsupported resume type. Upload a PDF, DOCX, or TXT file.",
                415,
                "unsupported_resume_type",
            )

        content = uploaded_file.stream.read(self.max_bytes + 1)
        if len(content) > self.max_bytes:
            size_mb = self.max_bytes // (1024 * 1024)
            raise AppError(
                f"Resume is too large. Maximum size is {size_mb} MB.",
                413,
                "resume_too_large",
            )
        if not content:
            raise AppError("The uploaded resume is empty.", 422, "empty_resume")

        try:
            if extension == ".txt":
                text = content.decode("utf-8-sig", errors="replace")
            elif extension == ".pdf":
                reader = PdfReader(BytesIO(content))
                text = "\n".join(page.extract_text() or "" for page in reader.pages)
            else:
                document = Document(BytesIO(content))
                text = "\n".join(paragraph.text for paragraph in document.paragraphs)
        except Exception as error:
            raise AppError(
                "The resume could not be read. Check that the file is not damaged or encrypted.",
                422,
                "resume_parse_error",
            ) from error

        cleaned = "\n".join(line.strip() for line in text.splitlines() if line.strip())
        if not cleaned:
            raise AppError(
                "No readable text was found in the resume. Scanned PDFs require OCR.",
                422,
                "resume_has_no_text",
            )

        truncated = len(cleaned) > self.max_characters
        return cleaned[: self.max_characters], {
            "filename": Path(filename).name,
            "type": extension.removeprefix("."),
            "characters_extracted": min(len(cleaned), self.max_characters),
            "truncated": truncated,
        }
