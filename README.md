# RagGPT: a personal knowledge-base chatbot

Upload your PDFs and text files, then ask questions in plain language. RagGPT finds the passages that
answer the question with **semantic search**. It answers **only from those passages** and cites the
file and page each fact came from. When your documents don't contain the answer, it says so
instead of making one up.

Built as an MCA project with a FastAPI backend, a React frontend, a local embedding model, ChromaDB
and free LLMs through OpenRouter.

![Chat answer with cited sources](docs/screenshots/app/chat.png)

## Highlights

- **Semantic retrieval:** passages are embedded locally with `BAAI/bge-small-en-v1.5`, so questions
  match by meaning rather than by shared keywords. On the evaluation set, hit@3 rose from **52% to 96%**
  compared with the original hashed bag-of-words embedding, and from **48% to 95%** on paraphrased
  questions ([details](#evaluation)).
- **Grounded answers with two safeguards.**
  1. Passages below a calibrated similarity threshold are never sent to the LLM. If nothing
     qualifies, the app replies "couldn't find anything" without calling the LLM at all.
  2. The prompt allows only facts from the numbered passages, requires a citation for each, and
     tells the model to say "I don't know" otherwise.
- **Sources for every answer:** file name, page, the passage text and its match score.
- **Safe model changes:** the vector index records which embedding model built it. The API refuses
  to run on an index built by a different model, and `python -m scripts.reindex` rebuilds it.
- **Resilient LLM calls:** if a model times out, is rate limited or fails, the next free model is
  tried. If all of them fail, the user gets a readable message instead of a bare 500.
- **Multi-user:** JWT login, with documents, vectors and chat history isolated per user.
- **Document management:** PDF and `.txt` upload, delete (removes the database rows, vectors and
  file), and saved chat history.
- **58 offline tests:** a deterministic fake embedder and a mocked LLM mean the suite needs no
  network, model download or API key. CI runs it on every push.

## Architecture

```mermaid
flowchart LR
    subgraph Browser
        UI[React + Vite SPA]
    end
    subgraph API[FastAPI backend]
        AUTH[JWT auth]
        ING[Ingest: parse PDF/TXT -> sentence chunks with page numbers]
        EMB[EmbeddingProvider: fastembed bge-small-en-v1.5, local ONNX]
        RET[Retriever: cosine top-k + similarity threshold]
        GEN[Grounded prompt + model fallback]
    end
    SQL[(SQLite: users, documents, chat history)]
    VDB[(ChromaDB: chunk vectors + model fingerprint)]
    FS[(uploads/)]
    LLM[[OpenRouter free LLMs]]

    UI -- upload --> AUTH --> ING --> EMB --> VDB
    ING --> FS
    ING --> SQL
    UI -- question --> AUTH --> RET
    RET -- embed query --> EMB
    RET -- search --> VDB
    RET -- passages above threshold --> GEN --> LLM
    RET -. nothing relevant .-> UI
    GEN -- answer + sources --> UI
    GEN --> SQL
```

**Upload:** the file is parsed page by page, normalised and split into overlapping chunks of about
800 characters that respect sentence boundaries (a sentence may run across a page break). The chunks
are embedded in batches and stored in Chroma with `user_id`, `document_id`, `filename` and `page`.
The metadata goes into SQLite.

**Question:** the question gets the BGE query instruction and is embedded. Chroma returns the
nearest chunks for that user, optionally limited to one document. Chunks below
`SIMILARITY_THRESHOLD` are dropped, and the rest become numbered, cited context for the LLM.

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, async SQLAlchemy + aiosqlite, Pydantic |
| Retrieval | fastembed (ONNX Runtime) with `BAAI/bge-small-en-v1.5`, ChromaDB (cosine HNSW), hand-written BM25 + RRF (optional hybrid mode) |
| Documents | pdfplumber, plain text |
| LLM | OpenRouter (free models, ordered fallback list) |
| Auth | bcrypt, JWT (python-jose) |
| Frontend | React 19, Vite 7, React Router 7, Tailwind |
| Quality | pytest + pytest-asyncio (offline), ESLint, GitHub Actions, retrieval evaluation harness |

## Screenshots

| Knowledge base | Refusing an out-of-scope question |
|---|---|
| ![Uploaded documents](docs/screenshots/app/upload.png) | ![Out-of-scope refusal](docs/screenshots/app/chat-refusal.png) |

## Run it locally

Prerequisites: Python 3.12, Node 20 or newer, and a free [OpenRouter API key](https://openrouter.ai/keys).

```bash
git clone https://github.com/Mohammad-Aakhil/RagGPT.git
cd RagGPT

# Backend
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
copy backend\.env.example backend\.env   # macOS/Linux: cp backend/.env.example backend/.env
# edit backend/.env: set JWT_SECRET_KEY and OPENROUTER_API_KEY
uvicorn backend.main:app --reload --port 8000

# Frontend (second terminal)
cd frontend
copy .env.example .env            # macOS/Linux: cp .env.example .env
npm install
npm run dev                       # http://localhost:5173
```

The first start downloads the embedding model (about 65 MB, once). After that, embedding works
offline.

**Docker:** `docker compose up --build` serves the app on http://localhost:8080 and the API on
port 8000. It needs `backend/.env`.

**Tests and evaluation:**

```bash
pytest -q                               # 58 offline tests
python -m eval.run_eval                 # regenerates eval/results.md
cd frontend && npm run lint && npm run build
```

**Upgrading an existing install:** indexes created before the semantic-embedding change hold
hash vectors. The API refuses to start on them and explains why. Stop the API, then run
`python -m scripts.reindex` once to re-embed every document from its original file.

## Evaluation

The retrieval was measured rather than assumed. [`eval/`](eval/) contains:
- three PDFs: an HR handbook, a plant-biology primer and a personal-finance guide
- 27 questions with a gold passage each (21 of them paraphrased so they share few words with the
  source)
- 6 out-of-scope questions

A question counts as a hit@k when one of the top k retrieved chunks contains its gold passage. The
run uses the app's real ingestion and search code (`python -m eval.run_eval`).

| Retriever (800-char chunks, 20 chunks) | hit@1 | hit@3 | MRR@10 | hit@3 paraphrased | hit@3 direct |
|---|---|---|---|---|---|
| Original: SHA-256 hashed bag-of-words, 512-d | 41% | 52% | 0.524 | 48% | 67% |
| BM25 keyword search | 48% | 74% | 0.606 | 67% | 100% |
| all-MiniLM-L6-v2 | 89% | 96% | 0.935 | 95% | 100% |
| **bge-small-en-v1.5 (shipped)** | **81%** | **96%** | **0.890** | **95%** | **100%** |
| bge-small-en-v1.5 + BM25 (hybrid RRF) | 74% | 85% | 0.803 | 81% | 100% |

**Threshold calibration (bge-small):**
- Every gold passage scored at least **0.58**; no out-of-scope question scored above **0.51**.
- At the shipped threshold of **0.50**, all answerable questions keep their gold passage, and 5 of 6
  out-of-scope questions get no context at all.
- The sixth is caught by the grounded prompt.

Full tables, including 400-character chunks and per-question ranks, are in
[`eval/results.md`](eval/results.md).

**End-to-end check with a live LLM:**

| Question | Result |
|---|---|
| "How long can a father or an adoptive mum stay off work after a baby arrives?" | "12 weeks of fully paid leave … [1]", citing `northwind_handbook.pdf`, page 1 |
| "Who won the FIFA World Cup in 2018?" | A short travel note scored 0.55, so it passed the threshold, but the model answered "I don't know based on your documents." |
| "What is the capital city of Australia?" | Refused at the threshold in under 0.1 s, with no LLM call |

## Design decisions

**Why `bge-small-en-v1.5` through fastembed?**
- It ties for the best hit@3 on the evaluation set and stays at 96% with smaller chunks, where
  MiniLM falls to 89%.
- It reads 512 tokens per chunk; MiniLM reads 256, so it would silently ignore the end of an
  800-character chunk.
- fastembed runs a quantized ONNX build of it with no PyTorch: about 70 MB of libraries plus a 65 MB model,
  and about 70 ms per chunk on a laptop CPU.
- It's free, works offline and has no rate limits, so a demo never depends on a hosted embeddings
  API.
- Vectors are L2-normalised and stored in a cosine-space collection. BGE's query instruction is
  added to questions only, following the model's training convention.

**Why not hybrid search by default?** BM25 plus reciprocal rank fusion is implemented
(`RETRIEVAL_MODE=hybrid`), but it scored lower (85% vs 96% hit@3). On small, single-topic documents
the keyword ranker promotes passages that share common words ("leave", "days") over the passage
that answers the question. It's kept as an option for keyword-heavy corpora such as codes and part
numbers.

**Why there is no fallback embedding:** if the configured model can't load, the API fails loudly.
A quiet fallback to a different embedding would put vectors from two incompatible spaces into one
index, and results would degrade without anyone noticing. The same reasoning drives the
model-fingerprint check on startup.

**Chunking:**
- Chunks are about 800 characters with 150 characters of overlap, made of whole sentences. The
  evaluation favoured 800 over 400 (MRR 0.89 vs 0.84).
- The document is chunked as one stream, so a sentence crossing a page break stays intact. An
  earlier per-page version cut one of the evaluation answers in half.
- Each chunk keeps the page where its new content starts, for citations.

**Grounding:**
- The threshold stops irrelevant context from reaching the LLM at all, which also saves a call.
- The prompt tells the model to use only the numbered passages, cite them, and reply "I don't know
  based on your documents" otherwise.
- When it does, the API reports `grounded: false` and shows no sources.
- I chose 0.50 rather than the "perfect on this set" 0.55, because the margin above the weakest
  gold passage (0.58) would be too thin on 33 questions. I prefer an occasional extra passage that
  the prompt filters out over refusing real questions.

## Known limitations

- An absolute cosine threshold can't separate topically adjacent text. In the example above, a
  travel note scored 0.55 against a football question. The prompt is the safety net there.
- Scanned PDFs without a text layer can't be read (there is no OCR).
- The evaluation set is small (33 questions over 3 documents), and the threshold should be
  re-calibrated with `python -m eval.run_eval` if you change the embedding model.
- Upload limits are enforced by the app, not a reverse proxy: the size check runs after the request
  body is received, and concurrent uploads can slightly exceed `MAX_DOCUMENTS`.
- Deleting a document removes its vectors and file, but past chat answers keep the passages they
  cited until you clear chat history.
- Free OpenRouter models come and go. Keep `OPENROUTER_CHAT_MODELS` current; `openrouter/free` is
  a catch-all last fallback.

## Project structure

```text
backend/            FastAPI app (see backend/README.md for a module map and the API reference)
  services/         auth, file parsing, embeddings/, retrieval, rag (Chroma), chat, history
  utils/chunking.py sentence-aware chunker with page tracking
  db/               SQLAlchemy entities + SQL migrations
frontend/           React app (pages, API client); design-mockups/ holds the original HTML mockups
eval/               retrieval evaluation: corpus, questions, harness, results
scripts/reindex.py  rebuild the vector index after an embedding-model change
tests/              offline pytest suite
docs/               project report generator, UML prompts, screenshots
```

## License

MIT. See [LICENSE](LICENSE).
