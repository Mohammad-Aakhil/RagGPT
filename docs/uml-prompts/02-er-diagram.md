# ER Diagram Prompt

```text
Generate an ER diagram for a project named "myGPT".

Entities:
1. User
- id (PK)
- email
- hashed_password
- created_at

2. Document
- id (PK)
- user_id (FK -> User.id)
- filename
- stored_path
- file_size_bytes
- page_count
- chunk_count
- created_at

3. DocumentChunk
- id (PK)
- document_id (FK -> Document.id)
- user_id (FK -> User.id)
- chunk_index
- char_count
- created_at

Relationships:
- One User has many Documents
- One User has many DocumentChunks
- One Document has many DocumentChunks

Make it a proper academic ER diagram with crow’s foot notation.
```
