import os
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import (
    ChatRequest,
    ChatResponse,
    DocumentsResponse,
    UploadResponse,
)
from services.pdf_service import extract_text_and_page_count, save_pdf_file
from utils.chunking import chunk_text
from services.embedding_service import get_embedding
from services.rag_service import (
    add_document_chunks,
    delete_document_chunks,
    init_vector_store,
    retrieve_relevant_chunks,
)
from services.document_service import (
    count_documents_for_user,
    delete_document_and_chunks,
    document_exists_for_user,
    list_recent_documents,
    save_document_and_chunks,
)
from services.chat_service import generate_answer
from db.session import init_database
from config import DEFAULT_USER_ID, MAX_DOCUMENTS, CHUNK_SIZE, CHUNK_OVERLAP, TOP_K

app = FastAPI(title="myGPT API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event() -> None:
    await init_database()
    init_vector_store()


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/documents", response_model=DocumentsResponse)
async def get_documents():
    documents = await list_recent_documents(DEFAULT_USER_ID, limit=100)
    return DocumentsResponse(documents=documents)


@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf" and not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    current_count = await count_documents_for_user(DEFAULT_USER_ID)
    if current_count >= MAX_DOCUMENTS:
        raise HTTPException(status_code=400, detail=f"Maximum limit of {MAX_DOCUMENTS} documents reached.")

    document_id = str(uuid.uuid4())
    stored_path = None

    try:
        content = await file.read()
        text, page_count = extract_text_and_page_count(content)

        if not text:
            raise HTTPException(status_code=400, detail="Could not extract text from PDF.")

        chunks = chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
        if not chunks:
            raise HTTPException(status_code=400, detail="No valid text chunks were generated from the PDF.")

        embeddings = [await get_embedding(chunk) for chunk in chunks]
        stored_path = save_pdf_file(document_id, file.filename, content)

        await add_document_chunks(
            user_id=DEFAULT_USER_ID,
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings,
        )

        await save_document_and_chunks(
            document_id=document_id,
            user_id=DEFAULT_USER_ID,
            filename=file.filename,
            stored_path=stored_path,
            file_size_bytes=len(content),
            page_count=page_count,
            chunks=chunks,
        )

        return UploadResponse(
            message="File uploaded and processed successfully.",
            processed_files=[file.filename],
            total_chunks=len(chunks),
            document_id=document_id,
        )
    except HTTPException:
        if stored_path and os.path.exists(stored_path):
            os.remove(stored_path)
        await delete_document_chunks(DEFAULT_USER_ID, document_id)
        await delete_document_and_chunks(document_id, DEFAULT_USER_ID)
        raise
    except Exception as e:
        if stored_path and os.path.exists(stored_path):
            os.remove(stored_path)
        await delete_document_chunks(DEFAULT_USER_ID, document_id)
        await delete_document_and_chunks(document_id, DEFAULT_USER_ID)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/chat")
def chat_info():
    return {"message": "Use POST /chat with a JSON body: {\"question\": \"your question here\"}"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        selected_document_id = request.selected_document_id
        if selected_document_id:
            exists = await document_exists_for_user(selected_document_id, DEFAULT_USER_ID)
            if not exists:
                selected_document_id = None

        relevant_chunks = await retrieve_relevant_chunks(
            request.question,
            user_id=DEFAULT_USER_ID,
            top_k=TOP_K,
            document_id=selected_document_id,
        )

        if not relevant_chunks:
            return ChatResponse(answer="No documents uploaded yet. Please upload a PDF first.")

        answer = await generate_answer(request.question, relevant_chunks)

        return ChatResponse(
            answer=answer,
            chunks=relevant_chunks,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
