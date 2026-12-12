# Sequence Diagram Prompt: Upload and Indexing

```text
Generate a UML sequence diagram for PDF upload and indexing in a project called "myGPT".

Participants:
- User
- React Frontend
- FastAPI Backend
- Auth Service
- PDF Service
- Chunking Utility
- Embedding Service
- SQLite Database
- ChromaDB
- File Storage

Flow:
- User selects PDF
- Frontend sends authenticated POST /upload
- Backend validates JWT
- Backend validates file type
- Backend reads PDF
- PDF service extracts text and page count
- Chunking utility splits text into chunks
- Embedding service generates embeddings
- Backend saves file to local storage
- Backend stores document metadata in SQLite
- Backend stores vectors/chunks in ChromaDB
- Backend returns success response with document_id

Make the sequence detailed but not overcrowded.
```
