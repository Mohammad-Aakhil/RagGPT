# Activity Diagram Prompt: Chat Workflow

```text
Generate a UML activity diagram for the chat/question answering workflow of a project called "myGPT".

Steps:
- Start
- User logs in
- User opens chat page
- Load document list from backend
- User selects one document or all documents
- User enters question
- Validate JWT
- Validate selected document ownership
- Retrieve relevant chunks from ChromaDB
- Are chunks found?
- If no: return "No documents uploaded yet"
- If yes: send context + question to OpenRouter
- Receive answer
- Return answer + source chunks
- Display answer
- End

Make it suitable for a final year project report.
```
