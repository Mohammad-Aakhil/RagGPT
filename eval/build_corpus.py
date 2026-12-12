"""Render eval/corpus_text.py into the PDFs used by the evaluation (eval/corpus/*.pdf).

    python -m eval.build_corpus        (needs: pip install -r requirements-dev.txt)
"""

from datetime import datetime, timezone
from pathlib import Path

from fpdf import FPDF

from eval.corpus_text import DOCUMENTS

OUT_DIR = Path(__file__).resolve().parent / "corpus"


def render(title: str, sections: list[tuple[str, str]], target: Path) -> None:
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_margins(left=22, top=20, right=22)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(0, 9, title, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    for heading, body in sections:
        pdf.set_font("Helvetica", "B", 12)
        pdf.multi_cell(0, 7, heading, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 6, body, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
    pdf.set_creation_date(datetime(2026, 1, 1, tzinfo=timezone.utc))  # fixed date = reproducible bytes
    pdf.output(str(target))


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    for filename, document in DOCUMENTS.items():
        render(document["title"], document["sections"], OUT_DIR / filename)
        print(f"wrote {OUT_DIR / filename}")


if __name__ == "__main__":
    main()
