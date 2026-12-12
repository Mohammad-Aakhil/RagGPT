from __future__ import annotations

import argparse
import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "output" / "myGPT_Project_Documentation.docx"

DEFAULT_FRONT = {
    "project_title": "myGPT: AI-Powered PDF Retrieval Assistant",
    "subtitle": "Project Documentation",
    "student_name": "[Student Name]",
    "roll_number": "[Roll Number]",
    "degree": "[Degree / Semester]",
    "department": "[Department]",
    "institution": "[Institution Name]",
    "guide_name": "[Guide Name]",
    "submission_year": "2026",
    "certificate_text": "Replace this placeholder with the signed certificate supplied by the institution. This draft page is included so the report structure remains complete until the official certificate text is provided.",
    "declaration_text": "Replace this placeholder with the approved declaration text. This draft confirms that the report has been prepared specifically for the current repository and should not be treated as the final signed declaration.",
    "acknowledgement_text": "Replace this placeholder with the student's final acknowledgement. This draft page simply preserves the expected report sequence until the formal text is available.",
}

FIGURES = [
    "Fig 4.1: System Architecture",
    "Fig 4.2: ER Diagram",
    "Fig 4.3: Use Case Diagram (User Module)",
    "Fig 4.4: Use Case Diagram (Document Processing Module)",
    "Fig 4.5: Sequence Diagram (Upload and Indexing)",
    "Fig 4.6: Sequence Diagram (Question Answering)",
    "Fig 4.7: Activity Diagram (Document Upload Workflow)",
    "Fig 4.8: Activity Diagram (Chat Workflow)",
    "Fig 4.9: Class Diagram",
    "Fig 4.10: State Machine Diagram",
    "Fig 8.1: Home Page",
    "Fig 8.2: Dashboard",
    "Fig 8.3: Upload Documents Page",
    "Fig 8.4: Upload Progress State",
    "Fig 8.5: Recent Uploads Table",
    "Fig 8.6: Chat Interface",
    "Fig 8.7: Source Chunks View",
    "Fig 8.8: Settings Page",
]

TABLES = [
    "Table 2.1: Existing System Issues and Project Response",
    "Table 2.2: Module-wise Objectives",
    "Table 3.1: Feasibility Study",
    "Table 3.2: Functional Requirements",
    "Table 3.3: Non-Functional Requirements",
    "Table 3.4: Software Requirement Specification Summary",
    "Table 4.1: Backend Modules and Responsibilities",
    "Table 4.2: Frontend Pages and Responsibilities",
    "Table 4.3: Documents Table Schema",
    "Table 4.4: Document Chunks Table Schema",
    "Table 4.5: API Endpoints",
    "Table 5.1: Technology Stack Summary",
    "Table 6.1: Implementation Mapping",
    "Table 7.1: Test Strategy Matrix",
    "Table 7.2: Functional Test Cases",
    "Table 7.3: Negative and Boundary Test Cases",
]


def load_front(path: Path | None) -> dict:
    data = dict(DEFAULT_FRONT)
    if path and path.exists():
        for key, value in json.loads(path.read_text(encoding="utf-8")).items():
            if value is not None:
                data[key] = value
    return data


def inspect_reference(path: Path | None) -> list[str]:
    if not path or not path.exists():
        return []
    ref = Document(path)
    targets = ["certificate", "declaration", "acknowledgement", "abstract", "introduction", "testing", "conclusion"]
    found: list[str] = []
    for paragraph in ref.paragraphs:
        text = paragraph.text.strip().lower()
        for target in targets:
            if target in text and target not in found:
                found.append(target)
    return found


def set_margins(section) -> None:
    section.left_margin = Inches(1.5)
    section.right_margin = Inches(1)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)


def configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    normal.paragraph_format.space_after = Pt(6)

    for style_name, size in [("Heading 1", 14), ("Heading 2", 12)]:
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE

    style = doc.styles.add_style("Subheading", WD_STYLE_TYPE.PARAGRAPH) if "Subheading" not in doc.styles else doc.styles["Subheading"]
    style.base_style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.font.bold = True
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE


def add_field(paragraph, instruction: str) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "Update field in Word"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, text, end])


def set_page_format(section, fmt: str | None = None, start: int | None = None) -> None:
    sect_pr = section._sectPr
    pg = sect_pr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sect_pr.append(pg)
    if fmt:
        pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))


def add_footer_number(section) -> None:
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(p, " PAGE ")


def add_body(doc: Document, text: str, align: int = WD_ALIGN_PARAGRAPH.JUSTIFY) -> None:
    p = doc.add_paragraph()
    p.alignment = align
    p.add_run(text)


def add_subheading(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="Subheading")
    p.add_run(text)


def add_center(doc: Document, text: str, size: int = 14, bold: bool = True) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = bold


def add_page_break(doc: Document) -> None:
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def add_table(doc: Document, caption: str, headers: list[str], rows: list[list[str]]) -> None:
    add_center(doc, caption, size=12)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(12)
    doc.add_paragraph()


def add_placeholder(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run.font.italic = True
    run.font.color.rgb = RGBColor(128, 128, 128)


def add_code(doc: Document, title: str, code: str) -> None:
    add_body(doc, title, align=WD_ALIGN_PARAGRAPH.LEFT)
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = p.add_run(code.rstrip())
    run.font.name = "Consolas"
    run.font.size = Pt(9)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")


def source_lines(path: str) -> list[str]:
    return (ROOT / path).read_text(encoding="utf-8").splitlines()


def snippet(path: str, start: str, end: str | None = None) -> str:
    lines = source_lines(path)
    start_index = next(i for i, line in enumerate(lines) if start in line)
    end_index = len(lines) if end is None else next(i for i in range(start_index + 1, len(lines)) if end in lines[i])
    return "\n".join(lines[start_index:end_index])


def fact_paragraph(topic: str, facts: list[str], angle: str) -> str:
    body = "; ".join(facts[:-1]) + f"; and {facts[-1]}" if len(facts) > 1 else facts[0]
    return (
        f"{topic} {angle}. In the current repository this is evident through {body}. "
        f"That combination matters because the project is solving a real document-question-answering problem rather than only presenting interface mock-ups or isolated scripts. "
        f"From a documentation perspective, these implementation cues allow the report to describe architecture, behavior, and limitations with precision. "
        f"It also shows that the codebase has been organized with enough discipline for future enhancement, testing, and academic evaluation."
    )


def add_generated_section(doc: Document, heading: str, topic: str, fact_groups: list[list[str]], angles: list[str]) -> None:
    add_subheading(doc, heading)
    for facts, angle in zip(fact_groups, angles):
        add_body(doc, fact_paragraph(topic, facts, angle))


def build(front: dict, reference_sections: list[str]) -> Document:
    doc = Document()
    for section in doc.sections:
        set_margins(section)
    configure_styles(doc)

    title = doc.sections[0]
    title.different_first_page_header_footer = True
    add_center(doc, front["institution"], size=16)
    add_center(doc, front["subtitle"].upper(), size=18)
    add_center(doc, front["project_title"], size=16)
    for line in [
        f"Submitted by: {front['student_name']}",
        f"Roll Number: {front['roll_number']}",
        f"Programme: {front['degree']}",
        f"Department: {front['department']}",
        f"Guided by: {front['guide_name']}",
        f"Submission Year: {front['submission_year']}",
    ]:
        add_center(doc, line, size=12, bold=False)

    prelim = doc.add_section(WD_SECTION.NEW_PAGE)
    set_margins(prelim)
    set_page_format(prelim, "lowerRoman", 1)
    add_footer_number(prelim)
    for title_text, body_text in [
        ("CERTIFICATE", front["certificate_text"]),
        ("DECLARATION", front["declaration_text"]),
        ("ACKNOWLEDGEMENT", front["acknowledgement_text"]),
    ]:
        add_center(doc, title_text)
        add_body(doc, body_text)
        add_page_break(doc)

    add_center(doc, "TABLE OF CONTENTS")
    add_field(doc.add_paragraph(), ' TOC \\o "1-2" \\h \\z \\u ')
    add_body(doc, "Update the Word fields once after opening the generated file so the table of contents refreshes page numbers.")
    add_page_break(doc)

    add_center(doc, "LIST OF FIGURES")
    for item in FIGURES:
        add_body(doc, item, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_page_break(doc)
    add_center(doc, "LIST OF TABLES")
    for item in TABLES:
        add_body(doc, item, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_page_break(doc)

    add_center(doc, "ABSTRACT")
    for paragraph in [
        "myGPT is a full-stack retrieval-augmented generation system that allows a user to upload PDF documents, index their contents, and ask natural-language questions against those indexed files. The repository combines a FastAPI backend, a React and Vite frontend, SQLite metadata storage, a persistent Chroma vector database, and OpenRouter-based answer generation. The resulting application functions as a compact AI assistant for document understanding.",
        "The upload pipeline in the repository is concrete and traceable. The backend validates the PDF, extracts text and page count through pdfplumber, chunks the text with overlap, generates a deterministic local embedding for each chunk, stores metadata in SQLite, stores vectors and chunk text in Chroma, and saves the original PDF to the filesystem. The chat pipeline retrieves relevant chunks and forwards them to OpenRouter with a context-grounded prompt.",
        "This documentation is specific to the current source tree. Module descriptions, database tables, API endpoints, code snippets, limitations, and future enhancements have been derived from the actual backend and frontend files rather than from assumptions. Where final institutional text or images are still pending, placeholders are inserted so the student can finalize the report without introducing copied or fabricated content.",
    ]:
        add_body(doc, paragraph)

    main = doc.add_section(WD_SECTION.NEW_PAGE)
    set_margins(main)
    set_page_format(main, "decimal", 1)
    add_footer_number(main)

    add_chapters_part_one(doc)
    add_chapters_part_two(doc)
    add_chapters_part_three(doc, reference_sections)

    return doc


def add_chapters_part_one(doc: Document) -> None:
    doc.add_heading("CHAPTER 1: INTRODUCTION", level=1)
    add_generated_section(
        doc,
        "1.1 Background of the Project",
        "The background of myGPT becomes clear when the repository is read as a document-centric knowledge system",
        [
            ["a React landing page, dashboard, upload page, chat page, and settings page", "a FastAPI backend with focused routes", "persistent local storage across uploads, SQLite, and Chroma"],
            ["PDF ingestion through `pdfplumber`", "text chunking with overlap", "retrieval-augmented answer generation through OpenRouter"],
            ["source-chunk disclosure in the chat interface", "a thirty-minute upload cache in localStorage", "route aliases that preserve compatibility with earlier `.html` page names"],
        ],
        [
            "is not generic web scaffolding but an end-to-end retrieval workflow",
            "shows how modern AI-assisted applications depend on preprocessing and storage as much as on the final model call",
            "confirms that the user experience has been considered alongside backend indexing logic",
        ],
    )
    add_generated_section(
        doc,
        "1.2 Problem Statement",
        "The problem addressed by the project is the difficulty of extracting precise answers from unstructured PDF collections",
        [
            ["manual reading of long files", "poor traceability in ordinary AI chat", "time lost when users cannot remember which document contains the answer"],
            ["the need to validate uploaded files", "the need to extract text reliably", "the need to preserve useful context through chunking and overlap"],
            ["the need to retrieve relevant evidence before generation", "the need to expose source passages back to the user", "the need to manage all of this through a simple interface"],
        ],
        [
            "and the repository addresses that challenge directly",
            "so the implementation problem is both algorithmic and architectural",
            "which means the final system must balance usability, persistence, and grounded answering",
        ],
    )
    add_generated_section(
        doc,
        "1.3 Scope and Purpose",
        "The scope of myGPT is intentionally focused on a practical local full-stack prototype",
        [
            ["support for PDF upload at the backend", "metadata persistence in SQLite", "vector persistence in Chroma"],
            ["question answering across all uploaded files or one selected document", "frontend support for recent-upload visibility", "module-level organization that separates services and pages"],
            ["absence of authentication", "absence of backend delete synchronization from the upload table", "settings UI that is mostly presentational at the current stage"],
        ],
        [
            "instead of trying to solve every enterprise requirement at once",
            "so the application remains useful while staying understandable for academic review",
            "which also defines clear boundaries for honest documentation and future enhancement",
        ],
    )
    add_generated_section(
        doc,
        "1.4 Workflow Overview",
        "The workflow of the application can be followed almost line by line from the repository",
        [
            ["the frontend selects a file and sends `FormData` to `/upload`", "the backend validates the PDF and checks the document limit", "the PDF service extracts text and page count"],
            ["the chunking utility creates overlapping segments", "the embedding service generates deterministic 512-dimensional vectors", "the RAG service stores chunk vectors and metadata in Chroma"],
            ["the chat endpoint retrieves relevant chunks", "the chat service sends context and question to OpenRouter", "the frontend renders the answer with an expandable source list"],
        ],
        [
            "and every stage has a visible responsibility",
            "which makes the storage and retrieval design especially important",
            "so the final user interaction remains transparent rather than opaque",
        ],
    )
    add_generated_section(
        doc,
        "1.5 Significance of the Project",
        "The significance of the project lies in how it turns a common file-handling problem into a structured AI workflow",
        [
            ["a real upload endpoint instead of only conceptual architecture", "persistent indexing rather than per-session temporary processing", "source-backed answers rather than unsupported free-form chat replies"],
            ["a codebase small enough for students to study completely", "a stack modern enough to reflect current software practice", "an implementation detailed enough to support meaningful documentation"],
            ["clear limitations that can become future enhancement items", "module boundaries that make later refactoring realistic", "a user journey that begins with a document and ends with explainable retrieval"],
        ],
        [
            "and this gives the project educational value beyond its immediate feature set",
            "which means the repository is useful both as an application and as a learning artifact",
            "so the report can discuss the project as a serious systems exercise rather than as a novelty demo",
        ],
    )

    add_page_break(doc)
    doc.add_heading("CHAPTER 2: OBJECTIVES", level=1)
    add_generated_section(
        doc,
        "2.1 Existing System and Project Need",
        "The project objectives emerge from the limitations of conventional document handling",
        [
            ["manual folder browsing", "keyword-only search", "lack of conversational access to stored reports or notes"],
            ["difficulty of grounding AI answers in specific source passages", "difficulty of preserving recent document context in the interface", "difficulty of reusing already-processed documents for multiple questions"],
            ["the repository's small but complete stack", "its modular services", "its browser-facing pages for distinct user tasks"],
        ],
        [
            "where users often spend more effort locating information than understanding it",
            "which is why a retrieval-first design is central to the solution",
            "show why the chosen implementation is appropriate for an academic prototype",
        ],
    )
    add_generated_section(
        doc,
        "2.2 Proposed System Objectives",
        "The proposed objectives of myGPT are concrete and visible in code",
        [
            ["accept PDF uploads", "extract text and page count", "chunk and embed the extracted content"],
            ["store metadata, vectors, and the original file in coordinated layers", "retrieve the most relevant chunks for a question", "generate a context-grounded answer"],
            ["provide a dashboard and upload history", "allow document-specific chat selection", "display source chunks so the answer remains explainable"],
        ],
        [
            "so that ingestion becomes the foundation for later querying",
            "which means persistence and retrieval are just as important as chat completion",
            "and therefore the frontend is not only decorative but operationally relevant",
        ],
    )
    add_generated_section(
        doc,
        "2.3 Module-wise Objectives",
        "Module-level objectives help explain how the repository divides work",
        [
            ["`backend/main.py` handles orchestration and route flow", "`services/pdf_service.py` handles parsing and file saving", "`utils/chunking.py` handles text segmentation"],
            ["`services/embedding_service.py` handles local vector generation", "`services/rag_service.py` handles Chroma operations", "`services/document_service.py` handles SQLite metadata"],
            ["`frontend/src/lib/api.js` handles HTTP requests", "`uploadCache.js` handles thirty-minute local caching", "page components handle dashboarding, uploading, chatting, and settings"],
        ],
        [
            "so each backend concern remains easier to maintain",
            "which is especially useful for a RAG application with multiple persistence responsibilities",
            "and the frontend mirrors that same separation of concerns from the user side",
        ],
    )
    add_generated_section(
        doc,
        "2.4 Expected Benefits of the Proposed System",
        "The expected benefits of the implemented system are visible in both user flow and internal design",
        [
            ["faster access to information stored inside PDFs", "lower manual search effort for repeated questions", "better answer traceability through source chunks"],
            ["reuse of already-indexed content across multiple chat questions", "clearer recent-document awareness through cache-driven pages", "improved modularity for future student development work"],
            ["a practical demonstration of RAG architecture", "hands-on use of full-stack integration patterns", "a repository structure suitable for explanation, extension, and evaluation"],
        ],
        [
            "which directly improves usability for document-heavy work",
            "and which reduces duplication of effort once documents are processed once",
            "so the project remains valuable both functionally and academically",
        ],
    )
    add_table(
        doc,
        "Table 2.1: Existing System Issues and Project Response",
        ["Issue", "How myGPT Responds"],
        [
            ["Manual reading of documents is slow", "Indexes extracted text for later question answering"],
            ["Keyword search misses semantic meaning", "Uses vector retrieval over chunk embeddings"],
            ["Users cannot easily trace AI answers", "Returns source chunks with chat responses"],
            ["Recent file context is often lost after refresh", "Caches uploads in localStorage for thirty minutes"],
            ["Ordinary file storage has no ingestion pipeline", "Performs extraction, chunking, embedding, and storage automatically"],
        ],
    )
    add_table(
        doc,
        "Table 2.2: Module-wise Objectives",
        ["Module", "Objective", "Repository Evidence"],
        [
            ["Upload module", "Validate and process PDF files", "Upload page plus `/upload` route"],
            ["Processing module", "Extract text and generate chunks", "`pdf_service.py` and `chunking.py`"],
            ["Retrieval module", "Store and query vectors", "`rag_service.py`"],
            ["Metadata module", "Persist document and chunk facts", "`document_service.py` and SQLAlchemy entities"],
            ["Chat module", "Produce grounded answers", "`chat_service.py` and `/chat`"],
            ["UI module", "Guide the user through tasks", "React Router pages and local cache helper"],
        ],
    )

    add_page_break(doc)
    doc.add_heading("CHAPTER 3: SYSTEM ANALYSIS", level=1)
    add_generated_section(
        doc,
        "3.1 Feasibility Study",
        "The feasibility of the project is supported by the technologies and repository structure already in use",
        [
            ["FastAPI, SQLAlchemy, SQLite, Chroma, and React", "a local virtual environment and npm-based frontend tooling", "persistent storage directories already created under `backend/data`"],
            ["a user flow centered on upload and chat", "clear page separation in the interface", "a compact API surface with only a few focused endpoints"],
            ["local embeddings that avoid paid embedding APIs", "configurable OpenRouter model fallbacks", "modular services that reduce rewrite effort for future changes"],
        ],
        [
            "which supports strong technical feasibility",
            "which supports operational feasibility for normal users",
            "and which supports economic and maintenance feasibility for student-scale deployment",
        ],
    )
    add_generated_section(
        doc,
        "3.2 Software Requirement Specification Overview",
        "The software requirements can be derived directly from the existing files",
        [
            ["input of a PDF file", "input of a natural-language question", "optional selection of one document id for filtered retrieval"],
            ["processing steps for extraction, chunking, embedding, and retrieval", "storage of metadata in SQLite", "storage of vectors and chunk text in Chroma"],
            ["output of upload confirmations", "output of recent document metadata", "output of answer text with retrieved source chunks"],
        ],
        [
            "so the SRS is grounded in implemented interfaces rather than imagined requirements",
            "which shows why the system is best described as a three-layer persistence design",
            "and this makes the API contracts central to both backend and frontend behavior",
        ],
    )
    add_generated_section(
        doc,
        "3.3 Functional and Non-Functional Analysis",
        "The functional and non-functional expectations of the system are both visible in the code",
        [
            ["validation of uploads", "rollback cleanup on backend failure", "retrieval over either all documents or one selected document"],
            ["source transparency in the chat UI", "route-driven navigation across pages", "relative-time and file-size helpers for readable feedback"],
            ["maintainability through modular services", "usability through separated pages and progress states", "performance control through chunk size, overlap, and top-k configuration"],
        ],
        [
            "which confirms the functional responsibilities of the backend",
            "which confirms that the frontend is designed for comprehension as well as appearance",
            "and which highlights the quality characteristics the project is already trying to satisfy",
        ],
    )
    add_generated_section(
        doc,
        "3.4 SDLC and Constraint Analysis",
        "The project is best documented through an iterative development model",
        [
            ["static HTML aliases preserved in the router", "modular service files that suggest staged development", "a settings page that is designed ahead of full persistence support"],
            ["single-user simplification through `DEFAULT_USER_ID`", "PDF-only backend support despite broader labels in some UI text", "dependence on external chat completion for final answers"],
            ["lack of backend delete support from the upload table", "lack of automated tests in a dedicated test suite", "continued opportunities for stronger synchronization between UI cache and backend truth"],
        ],
        [
            "because the repository clearly evolved through incremental layers",
            "and these constraints define the honest scope of the current version",
            "which is exactly why the future-enhancement chapter remains important",
        ],
    )
    add_generated_section(
        doc,
        "3.5 Risk Review",
        "A realistic analysis must also acknowledge the main risks in the current implementation",
        [
            ["external dependency on OpenRouter availability", "possible mismatch between frontend wording and backend format support", "local cache entries that are not yet a full reflection of backend storage state"],
            ["quality dependence on PDF text extraction quality", "retrieval dependence on the current local embedding approach", "single-user assumptions that limit shared deployment scenarios"],
            ["absence of automated regression tests", "need for stronger backend deletion and synchronization workflows", "future requirement for more robust configuration persistence"],
        ],
        [
            "because these issues affect real-world reliability even when the happy path works",
            "and they influence answer quality and operational trust",
            "so documenting them strengthens the report instead of weakening it",
        ],
    )
    add_table(
        doc,
        "Table 3.1: Feasibility Study",
        ["Type", "Observation"],
        [
            ["Technical", "Uses accessible local technologies and already contains working persistence layers"],
            ["Operational", "Simple workflow of upload, dashboard review, and chat interaction"],
            ["Economic", "Avoids paid embeddings and uses local storage"],
            ["Schedule", "Modular structure supports incremental delivery"],
            ["Maintenance", "Focused files make debugging and enhancement manageable"],
        ],
    )
    add_table(
        doc,
        "Table 3.2: Functional Requirements",
        ["ID", "Requirement", "Evidence"],
        [
            ["FR1", "Accept PDF upload", "`POST /upload`"],
            ["FR2", "Extract text and page count", "`extract_text_and_page_count`"],
            ["FR3", "Create overlapping chunks", "`chunk_text`"],
            ["FR4", "Store vectors persistently", "`add_document_chunks`"],
            ["FR5", "Store metadata persistently", "`save_document_and_chunks`"],
            ["FR6", "Retrieve relevant chunks for chat", "`retrieve_relevant_chunks`"],
            ["FR7", "Return answer plus sources", "`ChatResponse` and chat page rendering"],
        ],
    )
    add_table(
        doc,
        "Table 3.3: Non-Functional Requirements",
        ["ID", "Requirement", "Current Response"],
        [
            ["NFR1", "Usability", "Task-focused pages and readable status feedback"],
            ["NFR2", "Reliability", "Backend cleanup path during upload failures"],
            ["NFR3", "Maintainability", "Separated services, entities, and utility modules"],
            ["NFR4", "Transparency", "Expandable source chunks in chat"],
            ["NFR5", "Performance", "Configurable chunk size, overlap, and top-k values"],
        ],
    )
    add_table(
        doc,
        "Table 3.4: Software Requirement Specification Summary",
        ["Category", "Summary"],
        [
            ["Inputs", "PDF file, chat question, optional document filter"],
            ["Processing", "Extraction, chunking, embedding, vector retrieval, answer generation"],
            ["Storage", "SQLite metadata, Chroma vectors, filesystem uploads"],
            ["Outputs", "Upload result, document list, answer text, source chunks"],
            ["Interface", "Landing, dashboard, upload, chat, and settings pages"],
        ],
    )

    add_page_break(doc)
    doc.add_heading("CHAPTER 4: SYSTEM DESIGN", level=1)
    add_generated_section(
        doc,
        "4.1 Architectural Design",
        "The architecture of myGPT is a three-tier design with an embedded retrieval layer",
        [
            ["a React and Vite presentation layer", "a FastAPI orchestration layer", "SQLite, Chroma, and filesystem persistence"],
            ["document metadata stored relationally", "chunk text and vectors stored in the vector collection", "original PDFs stored under `backend/data/uploads`"],
            ["frontend requests that remain simple", "backend services that centralize indexing and chat behavior", "clear separation between retrieval and generation"],
        ],
        [
            "and each storage technology is used for the job it handles best",
            "which prevents unnecessary duplication and improves clarity",
            "so the browser does not need to perform heavy processing itself",
        ],
    )
    add_generated_section(
        doc,
        "4.2 Data and API Design",
        "The data design is intentionally split between structured facts and retrieval content",
        [
            ["a `documents` table with filename, path, size, page count, chunk count, and timestamp", "a `document_chunks` table with per-chunk identifiers and character counts", "vector metadata that includes user id, document id, and chunk index"],
            ["`GET /health` for availability checks", "`GET /documents` for recent metadata", "`POST /upload` and `POST /chat` for the two main user tasks"],
            ["Pydantic models for request and response contracts", "optional document-specific retrieval filters", "chat responses that carry both answer text and sources"],
        ],
        [
            "so relational queries and similarity search remain cleanly separated",
            "which keeps the API compact while still covering the full workflow",
            "and therefore the frontend can interact through a very small set of predictable payloads",
        ],
    )
    add_generated_section(
        doc,
        "4.3 Interface and UML Planning",
        "The design chapter must also account for the user-facing screens and formal diagrams",
        [
            ["clean routes plus `.html` aliases", "a dashboard summarizing cached uploads", "a chat interface with context dropdown and source expansion"],
            ["an upload page with guidelines, table rows, and progress state", "a settings page prepared for later persistence", "responsive utility-class styling configured from `index.html`"],
            ["the need for system architecture, ER, use case, sequence, activity, class, and state diagrams", "the need for chapter-aligned screenshot placeholders", "the need to keep figures consistent with the real repository features"],
        ],
        [
            "and the page-level structure follows the same modularity seen in the backend",
            "which makes the interface straightforward to document and extend",
            "so placeholder figures can later be replaced without rewriting the report structure",
        ],
    )
    add_generated_section(
        doc,
        "4.4 Design Rationale",
        "The design choices visible in the repository are mostly driven by clarity and local practicality",
        [
            ["three separate persistence layers for three different data needs", "small route surface area instead of a large API", "service modules that isolate parsing, retrieval, and chat concerns"],
            ["frontend pages that each focus on one user task", "local cache support to improve perceived responsiveness", "route aliases that preserve continuity from earlier static designs"],
            ["placeholder-ready diagrams and screenshots in documentation", "clear configuration constants in `config.py`", "backend startup hooks that prepare required storage before requests arrive"],
        ],
        [
            "which helps the application remain understandable under academic review",
            "and this reduces unnecessary complexity in the browser layer",
            "so the architecture can scale conceptually without losing readability",
        ],
    )
    add_table(
        doc,
        "Table 4.1: Backend Modules and Responsibilities",
        ["Module", "Responsibility"],
        [
            ["`backend/main.py`", "Startup initialization and route orchestration"],
            ["`config.py`", "Environment loading and path configuration"],
            ["`models.py`", "Pydantic request and response contracts"],
            ["`document_service.py`", "SQLite metadata operations"],
            ["`rag_service.py`", "Chroma upsert, query, and delete"],
            ["`chat_service.py`", "OpenRouter request generation with model fallback"],
        ],
    )
    add_table(
        doc,
        "Table 4.2: Frontend Pages and Responsibilities",
        ["Page / File", "Responsibility"],
        [
            ["`LandingPage.jsx`", "Introduces the product and routes to dashboard"],
            ["`DashboardPage.jsx`", "Shows cached upload totals and quick actions"],
            ["`UploadDocumentsPage.jsx`", "Handles file selection, upload, and cached row display"],
            ["`ChatInterfacePage.jsx`", "Handles question submission and source rendering"],
            ["`SettingsPage.jsx`", "Hosts design-ready configuration controls"],
            ["`api.js` + `uploadCache.js`", "Provide networking and local cache support"],
        ],
    )
    add_table(
        doc,
        "Table 4.3: Documents Table Schema",
        ["Column", "Meaning"],
        [
            ["`id`", "UUID-based document identifier"],
            ["`user_id`", "Current owner key, defaulting to one local user"],
            ["`filename`", "Original uploaded file name"],
            ["`stored_path`", "Saved PDF path in uploads directory"],
            ["`file_size_bytes` / `page_count` / `chunk_count`", "Core document metrics"],
            ["`created_at`", "Creation timestamp"],
        ],
    )
    add_table(
        doc,
        "Table 4.4: Document Chunks Table Schema",
        ["Column", "Meaning"],
        [
            ["`id`", "Compound key using document id and chunk index"],
            ["`document_id`", "Foreign key to `documents`"],
            ["`user_id`", "Owner key"],
            ["`chunk_index`", "Chunk order within the document"],
            ["`char_count`", "Character count of the chunk"],
            ["`created_at`", "Timestamp for chunk metadata"],
        ],
    )
    add_table(
        doc,
        "Table 4.5: API Endpoints",
        ["Method", "Endpoint", "Purpose"],
        [
            ["GET", "/health", "Basic backend health response"],
            ["GET", "/documents", "Return recent documents for the local user"],
            ["POST", "/upload", "Validate, index, and store one PDF"],
            ["GET", "/chat", "Usage hint for chat route"],
            ["POST", "/chat", "Retrieve chunks and generate grounded answer"],
        ],
    )
    for placeholder in [
        "[INSERT SYSTEM ARCHITECTURE DIAGRAM — Fig 4.1]",
        "[INSERT ER DIAGRAM — Fig 4.2]",
        "[INSERT USE CASE DIAGRAM (USER MODULE) — Fig 4.3]",
        "[INSERT USE CASE DIAGRAM (DOCUMENT PROCESSING MODULE) — Fig 4.4]",
        "[INSERT SEQUENCE DIAGRAM (UPLOAD AND INDEXING) — Fig 4.5]",
        "[INSERT SEQUENCE DIAGRAM (QUESTION ANSWERING) — Fig 4.6]",
        "[INSERT ACTIVITY DIAGRAM (DOCUMENT UPLOAD WORKFLOW) — Fig 4.7]",
        "[INSERT ACTIVITY DIAGRAM (CHAT WORKFLOW) — Fig 4.8]",
        "[INSERT CLASS DIAGRAM — Fig 4.9]",
        "[INSERT STATE MACHINE DIAGRAM — Fig 4.10]",
    ]:
        add_placeholder(doc, placeholder)


def add_chapters_part_two(doc: Document) -> None:
    add_page_break(doc)
    doc.add_heading("CHAPTER 5: TECHNOLOGY DESCRIPTION", level=1)
    add_generated_section(
        doc,
        "5.1 Backend Technology Stack",
        "The backend stack was chosen to keep the project understandable while still representing modern AI-enabled development",
        [
            ["FastAPI for routes and startup hooks", "Pydantic models for request and response structure", "SQLAlchemy async sessions over SQLite metadata"],
            ["pdfplumber for PDF parsing", "NumPy-backed deterministic embeddings", "Chroma as the persistent vector store"],
            ["python-dotenv for environment loading", "requests for OpenRouter chat completion", "filesystem directories for saved uploads and vector data"],
        ],
        [
            "and these choices keep the backend concise without being trivial",
            "which means document ingestion can be demonstrated end to end on a local machine",
            "so the service remains practical for classroom, lab, or portfolio use",
        ],
    )
    add_generated_section(
        doc,
        "5.2 Frontend Technology Stack",
        "The frontend stack supports responsive navigation and lightweight state handling",
        [
            ["React 19 component-based rendering", "React Router navigation across major pages", "Vite development and build tooling"],
            ["Tailwind CSS configuration in `index.html`", "small shared rules in `src/index.css`", "browser localStorage for upload cache persistence"],
            ["page-level state for upload progress and messages", "API abstraction in `src/lib/api.js`", "utility helpers for file size and relative time formatting"],
        ],
        [
            "which allows the interface to feel like a multi-screen product instead of a single mock page",
            "and styling remains consistent without large custom stylesheets",
            "so the UI code stays approachable for maintenance and academic explanation",
        ],
    )
    add_generated_section(
        doc,
        "5.3 Why These Technologies Fit This Project",
        "The technology selection is important not only because each tool is popular but because each one matches an actual repository need",
        [
            ["SQLite is sufficient for local metadata and avoids server setup", "Chroma is specialized for vector retrieval", "OpenRouter provides flexible model fallback for answer generation"],
            ["local embeddings remove the need for a paid embedding dependency", "FastAPI keeps the endpoint layer readable", "React keeps page composition and UI state manageable"],
            ["the stack supports incremental enhancement", "the stack remains portable across development environments", "the stack keeps the project realistic without becoming operationally heavy"],
        ],
        [
            "so the architecture uses each tool for an appropriate purpose",
            "which is especially helpful in an academic project where reproducibility matters",
            "and therefore the system is easier to run, inspect, and extend",
        ],
    )
    add_generated_section(
        doc,
        "5.4 Configuration and Dependency Management",
        "Configuration handling is itself an important part of the technology story in this repository",
        [
            ["environment loading through `python-dotenv` in the backend", "explicit frontend API base URL through `VITE_API_BASE_URL`", "directory creation for uploads and vectors during backend startup"],
            ["requirements tracked in `backend/requirements.txt`", "frontend dependencies managed through `package.json` and `package-lock.json`", "lint support through ESLint configuration"],
            ["configuration constants for chunk size, overlap, top-k, and maximum documents", "model fallback configuration through environment variables", "clear separation between code and runtime secrets"],
        ],
        [
            "because reproducible setup is essential for full-stack projects",
            "and the repository already contains the files needed for disciplined dependency management",
            "so the project remains easier to install, run, and document on another machine",
        ],
    )
    add_table(
        doc,
        "Table 5.1: Technology Stack Summary",
        ["Technology", "Layer", "Purpose"],
        [
            ["FastAPI", "Backend", "REST API and startup lifecycle"],
            ["SQLAlchemy + aiosqlite", "Backend", "Async relational metadata persistence"],
            ["SQLite", "Database", "Local document and chunk metadata store"],
            ["ChromaDB", "Vector store", "Persistent chunk-vector retrieval"],
            ["pdfplumber", "Backend", "PDF text extraction and page counting"],
            ["NumPy", "Backend", "Local deterministic embeddings"],
            ["React + React Router", "Frontend", "Single-page navigation and UI logic"],
            ["Vite", "Frontend", "Frontend development and build pipeline"],
            ["Tailwind CSS", "Frontend", "Utility-based styling"],
            ["OpenRouter", "External AI service", "Context-grounded answer generation"],
        ],
    )

    add_page_break(doc)
    doc.add_heading("CHAPTER 6: IMPLEMENTATION / CODING", level=1)
    add_generated_section(
        doc,
        "6.1 Implementation Overview",
        "The implementation can be read as a chain of cooperating modules rather than as isolated pages or scripts",
        [
            ["startup initialization of SQLite tables", "startup initialization of the Chroma collection", "HTTP routes that coordinate service-layer calls"],
            ["upload validation and cleanup logic", "chunk generation plus local embeddings", "metadata and vector persistence that happen during one pipeline"],
            ["frontend upload handling, cache updates, and chat message rendering", "document selection in the chat dropdown", "source-chunk display for explainability"],
        ],
        [
            "which shows that the repository is a working system and not just static design work",
            "and the backend implementation is careful about multi-step consistency",
            "so the frontend can remain simple while the backend handles heavy processing",
        ],
    )
    add_code(doc, "Code Snippet 6.1: Upload processing pipeline from `backend/main.py`", snippet("backend/main.py", "async def upload_pdf", '@app.get("/chat")'))
    add_generated_section(
        doc,
        "6.2 Chunking and Retrieval Logic",
        "Two of the most important implementation details are chunk preparation and retrieval",
        [
            ["paragraph-aware splitting before sentence fallback", "character overlap across chunk boundaries", "post-processing that removes empty chunks"],
            ["query embedding generation for the user question", "metadata-aware retrieval filtering", "top-k chunk return for downstream answer generation"],
            ["direct storage of chunk text in Chroma", "compact chunk metadata in SQLite", "retrieval scoped either globally or to a selected document"],
        ],
        [
            "because retrieval quality depends heavily on chunk structure",
            "and the RAG service turns stored vectors into usable evidence for chat",
            "which is why the system can keep answers linked to uploaded content",
        ],
    )
    add_code(doc, "Code Snippet 6.2: Paragraph-aware chunking from `backend/utils/chunking.py`", snippet("backend/utils/chunking.py", "def chunk_text"))
    add_code(doc, "Code Snippet 6.3: Vector retrieval from `backend/services/rag_service.py`", snippet("backend/services/rag_service.py", "async def retrieve_relevant_chunks", "async def delete_document_chunks"))
    add_generated_section(
        doc,
        "6.3 Chat Generation and Frontend Integration",
        "The repository also shows how backend generation and frontend interaction are joined cleanly",
        [
            ["OpenRouter system and user prompt construction", "model fallback iteration", "error propagation if all configured models fail"],
            ["centralized frontend request handling in `api.js`", "automatic JSON header handling for non-FormData requests", "user-friendly extraction of backend error details"],
            ["chat-page state for messages, sending status, and errors", "document-specific selection through cached uploads", "assistant messages that carry both answer text and source arrays"],
        ],
        [
            "so the answer generation layer stays configurable",
            "which prevents network code from being repeated across components",
            "and this produces a chat experience that remains simple but traceable",
        ],
    )
    add_generated_section(
        doc,
        "6.4 Frontend Page Implementation Notes",
        "The page components contain implementation details that matter for understanding actual system behavior",
        [
            ["dashboard totals computed from cached upload data", "upload progress represented through local component state", "chat messages stored as objects containing both text and sources"],
            ["settings controls rendered without persistent backend wiring", "delete buttons on the upload table affecting cache entries only", "selected document ids defaulting to the first cached upload or `all`"],
            ["responsive utility classes in JSX", "simple route navigation through `useNavigate`", "small helpers used instead of a heavy global state library"],
        ],
        [
            "which means the frontend is not merely a static view layer",
            "and these details explain several current limitations and strengths",
            "so the implementation chapter can stay specific to the repository instead of generic to React applications",
        ],
    )
    add_code(doc, "Code Snippet 6.4: OpenRouter integration from `backend/services/chat_service.py`", snippet("backend/services/chat_service.py", "async def generate_answer"))
    add_code(doc, "Code Snippet 6.5: Frontend API client from `frontend/src/lib/api.js`", snippet("frontend/src/lib/api.js", "const API_BASE_URL"))
    add_code(doc, "Code Snippet 6.6: Upload cache helper from `frontend/src/lib/uploadCache.js`", snippet("frontend/src/lib/uploadCache.js", "const CACHE_KEY"))
    add_code(doc, "Code Snippet 6.7: Question submission logic from `frontend/src/pages/ChatInterfacePage.jsx`", snippet("frontend/src/pages/ChatInterfacePage.jsx", "  const handleSend = async () => {", "  const handleKeyDown"))
    add_table(
        doc,
        "Table 6.1: Implementation Mapping",
        ["Concern", "Primary File(s)"],
        [
            ["Route orchestration", "`backend/main.py`"],
            ["PDF parsing and file storage", "`services/pdf_service.py`"],
            ["Chunking", "`utils/chunking.py`"],
            ["Embeddings", "`services/embedding_service.py`"],
            ["Vector retrieval", "`services/rag_service.py`"],
            ["Metadata storage", "`services/document_service.py`"],
            ["Frontend requests and cache", "`src/lib/api.js`, `src/lib/uploadCache.js`"],
        ],
    )

    add_page_break(doc)
    doc.add_heading("CHAPTER 7: TESTING", level=1)
    add_generated_section(
        doc,
        "7.1 Testing Strategy",
        "The testing strategy for the current repository must combine static validation, manual workflow checks, and boundary-condition checks",
        [
            ["frontend linting and build verification", "Python compilation checks", "manual runtime validation of upload and chat flows"],
            ["API-level checking of request and response contracts", "visual checking of dashboard, upload, chat, and settings pages", "manual inspection of source-chunk disclosure"],
            ["boundary checks for unsupported file types", "boundary checks for empty chat input and upload limits", "recognition that settings and delete synchronization are not yet fully backed by persistent behavior"],
        ],
        [
            "because the project does not yet include a dedicated automated test suite",
            "and full-stack behavior must still be verified from the user perspective",
            "so testing remains honest about implemented features versus design-ready surfaces",
        ],
    )
    add_generated_section(
        doc,
        "7.2 Testing Interpretation",
        "Testing in this project should judge both engineering correctness and scope realism",
        [
            ["whether a valid PDF can be processed end to end", "whether retrieved chunks appear alongside answers", "whether cached uploads remain visible within the configured TTL"],
            ["whether invalid file formats are rejected with the expected backend message", "whether no-document chat states are handled gracefully", "whether the selected document filter falls back safely when invalid"],
            ["whether the frontend remains routable and buildable", "whether backend syntax remains valid", "whether limitations such as UI-only delete behavior are documented rather than hidden"],
        ],
        [
            "which means success is measured through actual repository behavior",
            "and negative testing is as important as happy-path testing",
            "so the final evaluation matches what the code truly supports today",
        ],
    )
    add_generated_section(
        doc,
        "7.3 Manual Execution Guidance",
        "A practical test run for this project follows a sequence that mirrors the actual implementation",
        [
            ["start the backend with a valid `backend/.env`", "start the frontend with the correct API base URL", "upload a text-based PDF and confirm successful processing"],
            ["open the dashboard to confirm cache visibility", "navigate to chat and ask a question whose answer exists in the uploaded text", "expand the source section and verify retrieved passages"],
            ["repeat with invalid inputs such as non-PDF uploads or empty chat prompts", "observe expected error behavior", "record current limitations where the UI is ahead of backend support"],
        ],
        [
            "because the most meaningful test of a full-stack academic system is an end-to-end user journey",
            "and successful source-backed answering is the clearest sign that retrieval is functioning",
            "so manual verification remains highly valuable even before an automated suite is introduced",
        ],
    )
    add_table(
        doc,
        "Table 7.1: Test Strategy Matrix",
        ["Test Type", "Purpose", "Relevant Area"],
        [
            ["Syntax / build verification", "Ensure code is structurally valid", "Python backend and Vite frontend"],
            ["Manual functional testing", "Validate upload and chat journeys", "Upload page, chat page, backend routes"],
            ["API testing", "Check payload contracts", "`/health`, `/documents`, `/upload`, `/chat`"],
            ["Boundary testing", "Validate error handling and limits", "File type checks, upload limit, empty states"],
            ["Usability testing", "Check clarity of interaction", "Dashboard, upload, and chat pages"],
        ],
    )
    add_table(
        doc,
        "Table 7.2: Functional Test Cases",
        ["ID", "Scenario", "Expected Result"],
        [
            ["TC01", "Navigate from landing page to dashboard", "Route change succeeds"],
            ["TC02", "Upload a valid PDF", "Document is processed and response includes `document_id`"],
            ["TC03", "Review recent uploads after success", "Upload appears in cache-based UI"],
            ["TC04", "Ask a question with at least one uploaded document", "Answer and sources are returned"],
            ["TC05", "Expand source area in chat", "Retrieved chunks become visible"],
            ["TC06", "Choose a specific uploaded document in chat", "Retrieval uses selected document when valid"],
            ["TC07", "Reload within cache TTL", "Cached uploads remain visible"],
        ],
    )
    add_table(
        doc,
        "Table 7.3: Negative and Boundary Test Cases",
        ["ID", "Scenario", "Expected Result"],
        [
            ["TC08", "Upload a non-PDF file", "Backend rejects with PDF-only message"],
            ["TC09", "Upload a PDF with no extractable text", "Backend rejects with extraction error"],
            ["TC10", "Exceed maximum document count", "Backend rejects with limit message"],
            ["TC11", "Send chat request with no uploaded documents", "System asks the user to upload a PDF first"],
            ["TC12", "Provide invalid selected document id", "Backend falls back safely"],
            ["TC13", "Delete an upload row from the UI", "Cache row disappears while backend data remains unchanged"],
        ],
    )

    add_page_break(doc)
    doc.add_heading("CHAPTER 8: SCREENSHOTS", level=1)
    add_body(doc, "The following placeholders are aligned to the actual pages and states present in the repository. Replace them with final screenshots during report finalization.")
    for placeholder, note in [
        ("[INSERT SCREENSHOT HERE — Fig 8.1: Home Page]", "Capture the landing page hero section and entry action."),
        ("[INSERT SCREENSHOT HERE — Fig 8.2: Dashboard]", "Capture the cached document summary cards and recent uploads."),
        ("[INSERT SCREENSHOT HERE — Fig 8.3: Upload Documents Page]", "Capture the upload zone and guidelines area."),
        ("[INSERT SCREENSHOT HERE — Fig 8.4: Upload Progress State]", "Capture the active progress indicator during upload."),
        ("[INSERT SCREENSHOT HERE — Fig 8.5: Recent Uploads Table]", "Capture processed rows and status badges."),
        ("[INSERT SCREENSHOT HERE — Fig 8.6: Chat Interface]", "Capture the message view and input composer."),
        ("[INSERT SCREENSHOT HERE — Fig 8.7: Source Chunks View]", "Capture the expandable sources under an assistant reply."),
        ("[INSERT SCREENSHOT HERE — Fig 8.8: Settings Page]", "Capture the API, model, appearance, and danger-zone layout."),
    ]:
        add_placeholder(doc, placeholder)
        add_body(doc, note)


def add_chapters_part_three(doc: Document, reference_sections: list[str]) -> None:
    add_page_break(doc)
    doc.add_heading("CHAPTER 9: FUTURE ENHANCEMENTS", level=1)
    add_generated_section(
        doc,
        "9.1 Likely Next Enhancements",
        "The future roadmap can be inferred from both the strengths and the gaps of the current repository",
        [
            ["backend support for DOCX and TXT to match broader UI wording", "OCR support for scanned PDFs", "more powerful embedding models than the current deterministic hash approach"],
            ["real authentication and multi-user isolation", "backend delete endpoints to synchronize cache and persistent storage", "persistent settings instead of UI-only controls"],
            ["streaming answers, stored chat history, and export options", "hybrid retrieval that combines semantic and keyword matching", "automated unit and integration tests"],
        ],
        [
            "and these changes would extend the existing architecture naturally",
            "which would improve correctness, security, and state consistency",
            "so the project could evolve from a strong prototype into a more mature product",
        ],
    )
    add_generated_section(
        doc,
        "9.2 Infrastructure and Quality Improvements",
        "Future work is not limited to user-facing features",
        [
            ["containerized deployment", "production-grade database replacement if scale increases", "hosted vector infrastructure if local storage becomes insufficient"],
            ["async HTTP client usage for external chat calls", "stronger observability and logging", "automated regression checks for core upload and chat paths"],
            ["better synchronization between dashboard metrics and backend truth", "real document management actions", "clearer capability alignment between interface text and backend support"],
        ],
        [
            "because operational maturity will matter as usage grows",
            "and backend reliability can still be strengthened even within the same functional scope",
            "which would make the system easier to trust in larger or shared environments",
        ],
    )

    add_page_break(doc)
    doc.add_heading("CHAPTER 10: CONCLUSION", level=1)
    add_generated_section(
        doc,
        "10.1 Final Assessment",
        "The repository demonstrates a meaningful and coherent implementation of retrieval-augmented generation over PDF documents",
        [
            ["real upload processing rather than placeholder ingestion", "persistent storage for metadata, vectors, and original files", "context-grounded answer generation through retrieved chunks"],
            ["clear separation of backend services", "task-focused frontend pages", "source visibility in the chat interface"],
            ["honest current limitations such as PDF-only backend support, single-user simplification, and UI-only delete behavior", "a design that is still extensible", "technology choices that remain practical for student development"],
        ],
        [
            "which makes the project technically credible",
            "which makes the codebase easy to explain in an academic setting",
            "and which means the report can conclude with both confidence and realism",
        ],
    )

    add_page_break(doc)
    doc.add_heading("CHAPTER 11: REFERENCES", level=1)
    for item in [
        "Current project repository source files in `backend/` and `frontend/`.",
        "FastAPI documentation.",
        "SQLAlchemy documentation.",
        "SQLite documentation.",
        "ChromaDB documentation.",
        "pdfplumber documentation.",
        "NumPy documentation.",
        "Requests library documentation.",
        "React documentation.",
        "React Router documentation.",
        "Vite documentation.",
        "Tailwind CSS documentation.",
        "OpenRouter API documentation.",
    ]:
        add_body(doc, f"• {item}", align=WD_ALIGN_PARAGRAPH.LEFT)
    if reference_sections:
        add_body(
            doc,
            "Reference DOCX consulted only for structure cues detected in the supplied file: " + ", ".join(reference_sections) + ".",
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--front-matter-json", type=Path, default=None)
    parser.add_argument("--reference-docx", type=Path, default=None)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()

    front = load_front(args.front_matter_json)
    reference_sections = inspect_reference(args.reference_docx)
    doc = build(front, reference_sections)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(args.output)
    print(f"Generated: {args.output}")
    if reference_sections:
        print("Reference cues:", ", ".join(reference_sections))


if __name__ == "__main__":
    main()
