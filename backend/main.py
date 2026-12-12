import os
import uuid

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from backend.config import CHUNK_OVERLAP, CHUNK_SIZE, MAX_DOCUMENTS, TOP_K
from backend.db.entities import User
from backend.db.session import init_database
from backend.models import (
    ChatRequest,
    ChatResponse,
    DocumentsResponse,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UploadResponse,
    UserResponse,
)
from backend.services.auth_service import (
    authenticate_user,
    create_access_token,
    create_user,
    get_current_user,
    get_user_by_email,
)
from backend.services.chat_service import generate_answer
from backend.services.document_service import (
    count_documents_for_user,
    delete_document_and_chunks,
    document_exists_for_user,
    list_recent_documents,
    save_document_and_chunks,
)
from backend.services.embedding_service import get_embedding
from backend.services.pdf_service import extract_text_and_page_count, save_pdf_file
from backend.services.rag_service import (
    add_document_chunks,
    delete_document_chunks,
    init_vector_store,
    retrieve_relevant_chunks,
)
from backend.utils.chunking import chunk_text


app = FastAPI(title="myGPT API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event() -> None:
    await init_database()
    init_vector_store()


@app.post("/register", response_model=UserResponse, status_code=201)
async def register(request: RegisterRequest):
    existing_user = await get_user_by_email(request.email)
    if existing_user is not None:
        raise HTTPException(status_code=400, detail="Email is already registered.")

    user = await create_user(request.email, request.password)
    return UserResponse(
        id=user.id,
        email=user.email,
        created_at=user.created_at.isoformat(),
    )


@app.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    user = await authenticate_user(request.email, request.password)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    return TokenResponse(
        access_token=create_access_token(user_id=user.id, email=user.email),
    )


@app.get("/health")
def health_check(current_user: User = Depends(get_current_user)):
    return {"status": "ok"}


@app.get("/documents", response_model=DocumentsResponse)
async def get_documents(current_user: User = Depends(get_current_user)):
    documents = await list_recent_documents(current_user.id, limit=100)
    return DocumentsResponse(documents=documents)


@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    if file.content_type != "application/pdf" and not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    current_count = await count_documents_for_user(current_user.id)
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
            user_id=current_user.id,
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings,
        )

        await save_document_and_chunks(
            document_id=document_id,
            user_id=current_user.id,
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
        await delete_document_chunks(current_user.id, document_id)
        await delete_document_and_chunks(document_id, current_user.id)
        raise
    except Exception as error:
        if stored_path and os.path.exists(stored_path):
            os.remove(stored_path)
        await delete_document_chunks(current_user.id, document_id)
        await delete_document_and_chunks(document_id, current_user.id)
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/chat")
def chat_info(current_user: User = Depends(get_current_user)):
    return {"message": 'Use POST /chat with a JSON body: {"question": "your question here"}'}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, current_user: User = Depends(get_current_user)):
    try:
        selected_document_id = request.selected_document_id
        if selected_document_id:
            exists = await document_exists_for_user(selected_document_id, current_user.id)
            if not exists:
                selected_document_id = None

        relevant_chunks = await retrieve_relevant_chunks(
            request.question,
            user_id=current_user.id,
            top_k=TOP_K,
            document_id=selected_document_id,
        )

        if not relevant_chunks:
            return ChatResponse(answer="No documents uploaded yet. Please upload a PDF first.")

        answer = await generate_answer(request.question, relevant_chunks)

        return ChatResponse(answer=answer, chunks=relevant_chunks)
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
