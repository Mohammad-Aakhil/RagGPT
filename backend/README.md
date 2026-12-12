# Backend (FastAPI)

See the [project README](../README.md) for setup, architecture and evaluation. This page is a map of
the backend code.

## Modules

| Path | Responsibility |
|---|---|
| `main.py` | API routes, upload/delete orchestration, error handlers, CORS, startup (DB migrations + vector index check) |
| `config.py` | Every setting, read from environment variables / `backend/.env` (template: `.env.example`) |
| `models.py` | Pydantic request/response schemas |
| `db/` | Async SQLAlchemy engine, entities (`users`, `documents`, `document_chunks`, `chat_messages`) and the SQL migration runner (`db/migrations/*.sql`) |
| `services/auth_service.py` | bcrypt password hashing, JWT issue/verify, `get_current_user` dependency |
| `services/file_service.py` | PDF (pdfplumber) and `.txt` parsing into `(page, text)` pairs; storing/removing originals |
| `utils/chunking.py` | Sentence-aware chunking with overlap and page tracking (sentences may span pages) |
| `services/embeddings/` | `EmbeddingProvider` interface and the `fastembed` implementation (local ONNX, `BAAI/bge-small-en-v1.5`) |
| `services/rag_service.py` | Chroma wrapper: indexing, cosine search with threshold, hybrid mode, model-mismatch guard, rebuild |
| `services/retrieval.py` | Tokenizer, BM25 and reciprocal rank fusion (pure functions) |
| `services/chat_service.py` | Grounded prompt, OpenRouter call with model fallback, readable provider errors |
| `services/document_service.py` | Document metadata in SQLite |
| `services/history_service.py` | Per-user chat history |

## API

All routes except `/register` and `/login` need `Authorization: Bearer <token>`, and every query is
scoped to the token's user.

| Method | Path | Notes |
|---|---|---|
| `POST` | `/register` | `{email, password}` (password >= 6 chars) |
| `POST` | `/login` | returns `{access_token, token_type}` |
| `GET` | `/health` | `{"status": "ok"}` |
| `GET` | `/documents` | the user's documents |
| `POST` | `/upload` | multipart `file`; `.pdf` or `.txt`, max `MAX_UPLOAD_MB` |
| `DELETE` | `/documents/{id}` | removes the SQLite rows, the vectors and the stored file; 404 for other users' ids |
| `POST` | `/chat` | `{question, selected_document_id?}` -> `{answer, sources[], grounded}`; 503 with a readable message when every LLM fails |
| `GET` | `/chat/history` | the user's saved messages (with sources) |
| `DELETE` | `/chat/history` | clear the user's history |

Each source is `{document_id, filename, page, chunk_index, text, score}` where `score` is the cosine
similarity to the question.

## Maintenance

```bash
python -m scripts.reindex --dry-run   # show what would be re-embedded
python -m scripts.reindex             # rebuild the vector index with the configured model
```

Run it with the API stopped, after changing `EMBEDDING_MODEL`. Until then the API refuses to start, so vectors from two
different models are never mixed.

## Storage

Under `DATA_DIR` (default `backend/data/`, git-ignored): `mygpt.db` (SQLite), `vector_db/` (Chroma)
and `uploads/` (original files).
