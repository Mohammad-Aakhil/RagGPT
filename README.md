# myGPT Project

This repository contains a full-stack PDF RAG assistant:

- `frontend/`: React + Vite app for upload, dashboard, and chat UI.
- `backend/`: FastAPI service with async SQLite metadata storage and persistent vector retrieval.

## Architecture Overview

### End-to-End Flow
1. User uploads a PDF from `frontend`.
2. `backend` saves the file to disk, extracts text, chunks text, and generates embeddings.
3. `backend` stores:
   - File + document metadata in SQLite (`documents`, `document_chunks`)
   - Chunk vectors in Chroma (persistent vector DB)
4. User asks a question in chat.
5. `backend` retrieves top relevant chunks from Chroma and sends them to OpenRouter chat completion.
6. Response + source chunks are returned to the frontend.

### Storage Layers
- **SQLite (async SQLAlchemy)**: document metadata and chunk metadata.
- **Chroma (persistent)**: vector embeddings and chunk text for similarity search.
- **Filesystem**: original uploaded PDFs (`backend/data/uploads`).

## Repository Structure

```text
backend/
  data/                # sqlite db, vector db, uploaded PDFs
  db/                  # async SQLAlchemy setup and entities
  services/            # chat/pdf/rag/document services
  utils/               # chunking logic
  main.py              # FastAPI app
frontend/
  src/
    pages/             # UI routes
    lib/               # API client + local upload cache
```

## Quick Start

## 1) Backend

Create/update `backend/.env`:

```env
OPENROUTER_API_KEY=your_openrouter_key
OPENROUTER_CHAT_MODELS=z-ai/glm-4.5-air:free
OPENROUTER_TIMEOUT_SECONDS=60
OPENROUTER_SITE_URL=http://localhost:5173
OPENROUTER_APP_NAME=myGPT
```

Install dependencies:

```powershell
.\mygpt-venv\Scripts\pip.exe install -r backend\requirements.txt
```

Run backend:

```powershell
.\mygpt-venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
```

## 2) Frontend

Set `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Install and run:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

## API Summary

- `GET /health`
- `GET /documents`
- `POST /upload` (PDF file)
- `POST /chat` with body:
  - `question: string`
  - `selected_document_id?: string`

## Notes

- Current implementation uses one default local user (`DEFAULT_USER_ID`) for simplicity.
- Frontend keeps a 30-minute local upload cache for fast UI rendering.
- Upload limit is controlled by backend `MAX_DOCUMENTS` (currently `10`).
