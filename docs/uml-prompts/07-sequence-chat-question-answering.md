# Sequence Diagram Prompt: Chat Question Answering

```text
Generate a UML sequence diagram for question answering in a project called "myGPT".

Participants:
- User
- React Frontend
- FastAPI Backend
- Auth Service
- ChromaDB
- OpenRouter
- SQLite Database

Flow:
- User selects a document or chooses all documents
- User enters question
- Frontend sends authenticated POST /chat
- Backend validates JWT
- Backend verifies selected document belongs to user
- Backend generates embedding for the question
- Backend queries ChromaDB for relevant chunks
- Backend sends context + question to OpenRouter
- OpenRouter returns answer
- Backend returns answer + source chunks
- Frontend displays answer and sources

Use proper UML sequence style.
```
