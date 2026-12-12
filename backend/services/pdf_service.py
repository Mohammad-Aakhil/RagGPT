import io
from pathlib import Path

import pdfplumber

from backend.config import UPLOADS_DIR


def extract_text_and_page_count(pdf_bytes: bytes) -> tuple[str, int]:
    """
    Extracts raw text and page count from an uploaded PDF byte stream.
    """
    text = ""
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n\n"
    return text.strip(), page_count


def save_pdf_file(document_id: str, original_filename: str, pdf_bytes: bytes) -> str:
    """
    Saves uploaded PDF bytes to the uploads directory and returns absolute path.
    """
    safe_name = Path(original_filename).name.replace(" ", "_")
    target = UPLOADS_DIR / f"{document_id}__{safe_name}"
    target.write_bytes(pdf_bytes)
    return str(target)
