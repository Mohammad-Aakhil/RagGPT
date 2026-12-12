# Class Diagram Prompt

```text
Generate a UML class diagram for a project called "myGPT".

Include classes:
- User
- Document
- DocumentChunk
- ChatRequest
- ChatResponse
- UploadResponse
- AuthService
- DocumentService
- PDFService
- EmbeddingService
- RAGService
- ChatService

Important attributes/method hints:
- User: id, email, hashed_password, created_at
- Document: id, user_id, filename, stored_path, file_size_bytes, page_count, chunk_count, created_at
- DocumentChunk: id, document_id, user_id, chunk_index, char_count, created_at
- AuthService: hash_password(), verify_password(), create_access_token(), get_current_user()
- PDFService: extract_text_and_page_count(), save_pdf_file()
- EmbeddingService: get_embedding()
- RAGService: add_document_chunks(), retrieve_relevant_chunks(), delete_document_chunks()
- DocumentService: save_document_and_chunks(), list_recent_documents(), count_documents_for_user()
- ChatService: generate_answer()

Show associations between User, Document, and DocumentChunk clearly.
```
