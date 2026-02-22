# Backend (FastAPI + Async SQLite + Chroma)

This backend powers document upload and RAG chat.

## Tech Stack

- FastAPI
- SQLAlchemy async engine + `aiosqlite`
- ChromaDB (persistent vector store)
- pdfplumber (PDF extraction)
- OpenRouter chat completion

## Core Modules

- `main.py`
  - API routes and orchestration.
  - Initializes DB + vector store at startup.
- `db/session.py`
  - Async engine/session (`sqlite+aiosqlite`).
- `db/entities.py`
  - `documents` and `document_chunks` tables.
- `services/rag_service.py`
  - Persistent Chroma collection.
  - Vector insert/query/delete.
- `services/document_service.py`
  - Document metadata CRUD operations.
- `services/pdf_service.py`
  - Extract text + page count, persist uploaded PDF.
- `services/chat_service.py`
  - OpenRouter chat calls with model fallback list.
- `services/embedding_service.py`
  - Local hash-based embedding generator.

## Data Model

### `documents`
- `id` (uuid string)
- `user_id`
- `filename`
- `stored_path`
- `file_size_bytes`
- `page_count`
- `chunk_count`
- `created_at`

### `document_chunks`
- `id` (`{document_id}:{chunk_index}`)
- `document_id` FK
- `user_id`
- `chunk_index`
- `char_count`
- `created_at`

## API Endpoints

## `GET /health`
Basic service health.

## `GET /documents`
Returns recent stored document metadata.

## `POST /upload`
Multipart upload (`file`).

Behavior:
1. Validate PDF.
2. Enforce max document limit.
3. Extract text and page count.
4. Chunk text.
5. Compute embeddings.
6. Save PDF to disk.
7. Save vectors in Chroma.
8. Save metadata in SQLite.

Response includes:
- `message`
- `processed_files`
- `total_chunks`
- `document_id`

## `POST /chat`
Body:

```json
{
  "question": "your question",
  "selected_document_id": "optional-document-id"
}
```

Behavior:
- Retrieve relevant chunks from Chroma (global or filtered by document id).
- Generate response from OpenRouter using retrieved context.

## Configuration

Configured in `config.py` (loads `backend/.env`):

- `OPENROUTER_API_KEY`
- `OPENROUTER_CHAT_MODELS` (comma-separated fallback order)
- `OPENROUTER_TIMEOUT_SECONDS`
- `OPENROUTER_SITE_URL`
- `OPENROUTER_APP_NAME`
- `DEFAULT_USER_ID`
- `SQLITE_DATABASE_URL` (optional override)
- `VECTOR_COLLECTION_NAME` (optional override)
- `MAX_DOCUMENTS`, `CHUNK_SIZE`, `CHUNK_OVERLAP`, `TOP_K`

## Run

```powershell
.\mygpt-venv\Scripts\pip.exe install -r backend\requirements.txt
.\mygpt-venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
```

## Persistence Paths

- SQLite: `backend/data/mygpt.db` (default)
- Chroma: `backend/data/vector_db`
- Uploaded PDFs: `backend/data/uploads`
