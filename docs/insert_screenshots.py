"""Replace screenshot placeholders in the project documentation with actual images."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches

ROOT = Path(__file__).resolve().parent
DOCX_PATH = ROOT / "output" / "myGPT_Project_Documentation.docx"
SCREENSHOTS = ROOT / "screenshots"

# Map placeholder text fragments to screenshot filenames
MAPPING = {
    "Fig 8.1: Home Page": "fig_8_1_home_page.png",
    "Fig 8.2: Dashboard": "fig_8_2_dashboard.png",
    "Fig 8.3: Upload Documents Page": "fig_8_3_upload_documents.png",
    "Fig 8.4: Upload Progress State": "fig_8_4_upload_progress.png",
    "Fig 8.5: Recent Uploads Table": "fig_8_5_recent_uploads.png",
    "Fig 8.6: Chat Interface": "fig_8_6_chat_interface.png",
    "Fig 8.7: Source Chunks View": "fig_8_7_source_chunks.png",
    "Fig 8.8: Settings Page": "fig_8_8_settings.png",
}


def main() -> None:
    if not DOCX_PATH.exists():
        raise FileNotFoundError(f"Document not found: {DOCX_PATH}")

    doc = Document(str(DOCX_PATH))
    replaced = 0

    for i, paragraph in enumerate(doc.paragraphs):
        text = paragraph.text.strip()
        if not text.startswith("[INSERT SCREENSHOT HERE"):
            continue

        matched_key = None
        for key in MAPPING:
            if key in text:
                matched_key = key
                break

        if matched_key is None:
            continue

        img_path = SCREENSHOTS / MAPPING[matched_key]
        if not img_path.exists():
            print(f"  WARNING: Screenshot not found: {img_path}")
            continue

        # Clear the placeholder text
        for run in paragraph.runs:
            run.text = ""

        # Reset paragraph formatting
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Add the image
        run = paragraph.add_run()
        run.add_picture(str(img_path), width=Inches(5.5))

        # Add caption below
        caption_text = matched_key
        caption_run = paragraph.add_run(f"\n{caption_text}")
        caption_run.font.size = None  # inherit
        caption_run.bold = True

        replaced += 1
        print(f"  Replaced: {matched_key}")

    doc.save(str(DOCX_PATH))
    print(f"\nDone! Replaced {replaced} placeholders in {DOCX_PATH.name}")


if __name__ == "__main__":
    main()
