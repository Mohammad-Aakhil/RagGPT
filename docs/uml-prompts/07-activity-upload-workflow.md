# Activity Diagram Prompt: Upload Workflow

```text
Generate a UML activity diagram for the PDF upload workflow of a project called "myGPT".

Steps:
- Start
- User chooses file
- Check authentication
- Validate PDF type
- Check document limit
- Extract text
- Is text extracted successfully?
- Chunk text
- Generate embeddings
- Save PDF to local storage
- Save metadata to SQLite
- Save vectors to ChromaDB
- Return success
- On failure: cleanup partial data
- End

Use decision diamonds and a professional academic layout.
```
