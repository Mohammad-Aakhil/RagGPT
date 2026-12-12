# System Architecture Prompt

```text
Generate a clean UML system architecture diagram for a full-stack project named "myGPT".

Project details:
- Frontend: React + Vite
- Backend: FastAPI
- Auth: JWT login/signup
- Metadata database: SQLite
- Vector database: ChromaDB
- File storage: local filesystem for uploaded PDFs
- AI provider: OpenRouter
- Core flow:
  1. User signs up / logs in
  2. User uploads PDF
  3. Backend extracts text with pdfplumber
  4. Backend chunks text
  5. Backend generates local embeddings
  6. Metadata is stored in SQLite
  7. Embeddings/chunks are stored in ChromaDB
  8. User asks a question
  9. Backend retrieves relevant chunks
  10. Backend sends context + question to OpenRouter
  11. Answer is returned to frontend

Show:
- User
- React frontend
- FastAPI backend
- Auth module
- PDF processing module
- Chunking module
- Embedding module
- SQLite
- ChromaDB
- OpenRouter
- Local uploads folder

Style:
- academic
- neat labels
- black and white or light grayscale
- suitable for MCA/BCA project report
```
