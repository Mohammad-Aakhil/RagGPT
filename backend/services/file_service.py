"""Reading uploaded files into (page_number, text) pairs and storing the originals on disk."""

from __future__ import annotations

import io
import re
from pathlib import Path

import pdfplumber

from backend.config import SUPPORTED_EXTENSIONS, UPLOADS_DIR

# Plain text has no pages; split it into synthetic "pages" so citations stay meaningful.
TEXT_PAGE_CHARS = 3000


class UnsupportedFileError(ValueError):
    """The upload is not a supported type or contains no readable text."""


def file_extension(filename: str) -> str:
    return Path(filename or "").suffix.lower()


def validate_extension(filename: str) -> str:
    extension = file_extension(filename)
    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise UnsupportedFileError(f"Unsupported file type. Supported types: {supported}.")
    return extension


def extract_pdf_pages(pdf_bytes: bytes) -> tuple[list[tuple[int, str]], int]:
    """Return ([(page_number, text), ...] for pages that have text, total_page_count)."""
    pages: list[tuple[int, str]] = []
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            page_count = len(pdf.pages)
            for number, page in enumerate(pdf.pages, start=1):
                text = (page.extract_text() or "").strip()
                if text:
                    pages.append((number, text))
    except Exception as error:  # noqa: BLE001 - pdfplumber raises many different types on bad input
        raise UnsupportedFileError(f"Could not read this PDF: {error}") from error
    return pages, page_count


def extract_text_pages(data: bytes) -> tuple[list[tuple[int, str]], int]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    text = text.strip()
    if not text:
        return [], 1
    pages: list[tuple[int, str]] = []
    while text:
        cut = len(text)
        if cut > TEXT_PAGE_CHARS:
            # prefer a paragraph break, then a sentence end, then any whitespace
            window = text[:TEXT_PAGE_CHARS]
            cut = max(window.rfind("\n\n"), window.rfind(". ") + 1, 0) or window.rfind(" ")
            cut = cut if cut > TEXT_PAGE_CHARS // 2 else TEXT_PAGE_CHARS
        pages.append((len(pages) + 1, text[:cut].strip()))
        text = text[cut:].strip()
    return pages, len(pages)


def extract_pages(filename: str, data: bytes) -> tuple[list[tuple[int, str]], int]:
    """Dispatch on file extension. Raises UnsupportedFileError for bad types or empty files."""
    extension = validate_extension(filename)
    pages, page_count = extract_pdf_pages(data) if extension == ".pdf" else extract_text_pages(data)
    if not pages:
        raise UnsupportedFileError("Could not extract any text from this file.")
    return pages, page_count


def save_upload_file(document_id: str, original_filename: str, data: bytes) -> str:
    """Save the original upload and return its absolute path."""
    # keep only portable characters: Windows rejects <>:"|?* and very long names
    safe_name = re.sub(r"[^\w.-]", "_", Path(original_filename).name)[-120:] or "upload"
    target = UPLOADS_DIR / f"{document_id}__{safe_name}"
    target.write_bytes(data)
    return str(target)


def remove_stored_file(stored_path: str | None) -> None:
    if not stored_path:
        return
    path = Path(stored_path)
    # only ever delete inside the uploads directory
    if path.is_file() and UPLOADS_DIR.resolve() in path.resolve().parents:
        path.unlink()
