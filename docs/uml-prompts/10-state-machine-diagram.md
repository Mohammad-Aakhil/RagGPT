# State Machine Diagram Prompt

```text
Generate a UML state machine diagram for a document in a project called "myGPT".

States:
- New
- Uploaded
- Validated
- Text Extracted
- Chunked
- Embedded
- Stored in SQLite
- Stored in ChromaDB
- Ready for Chat
- Error / Failed

Transitions:
- upload received
- validation passed / failed
- extraction success / failure
- chunking success
- embedding success
- metadata saved
- vector save success
- ready for retrieval
- cleanup on error

Use proper UML state machine notation.
```
