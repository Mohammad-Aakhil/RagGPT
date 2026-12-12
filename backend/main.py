import asyncio
import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, File, HTTPException, Request, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.config import CHUNK_OVERLAP, CHUNK_SIZE, CORS_ORIGINS, MAX_DOCUMENTS, MAX_UPLOAD_BYTES
from backend.db.entities import User
from backend.db.session import init_database
from backend.models import (
    ChatHistoryResponse,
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
from backend.services.chat_service import NOT_IN_CONTEXT_ANSWER, ChatProviderError, generate_answer
from backend.services.document_service import (
    count_documents_for_user,
    delete_document_and_chunks,
    document_exists_for_user,
    get_document_for_user,
    list_recent_documents,
    save_document_and_chunks,
)
from backend.services.embeddings import EmbeddingError
from backend.services.file_service import (
    UnsupportedFileError,
    extract_pages,
    remove_stored_file,
    save_upload_file,
    validate_extension,
)
from backend.services.history_service import clear_history, list_history, save_exchange
from backend.services.rag_service import (
    add_document_chunks,
    delete_document_chunks,
    init_vector_store,
    retrieve_relevant_chunks,
)
from backend.utils.chunking import chunk_pages
from backend.utils.timeutils import iso_utc

logger = logging.getLogger("raggpt")

NO_DOCUMENTS_ANSWER = "No documents uploaded yet. Please upload a PDF or text file first."


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_database()
    # Loads the embedding model and refuses to start if the stored index was built by a different one.
    init_vector_store()
    yield


app = FastAPI(title="RagGPT API", lifespan=lifespan)


@app.middleware("http")
async def unhandled_error_middleware(request: Request, call_next):
    """Turn unexpected exceptions into a JSON 500.

    Registered *before* CORSMiddleware so it sits inside it: the error response still carries CORS
    headers and the browser shows the message instead of an opaque CORS failure. (A plain
    `exception_handler(Exception)` runs outside CORSMiddleware.)
    """
    try:
        return await call_next(request)
    except Exception:  # noqa: BLE001
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Something went wrong on the server. Please try again."})


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(EmbeddingError)
async def embedding_error_handler(_request: Request, error: EmbeddingError):
    logger.error("Embedding failure: %s", error)  # details (paths, model errors) stay in the server log
    return JSONResponse(
        status_code=503,
        content={"detail": "The embedding model is unavailable right now. Please try again in a minute."},
    )


def _prepare_chunks(filename: str, content: bytes):
    """CPU-bound parsing + chunking, run in a worker thread so it never blocks the event loop."""
    pages, page_count = extract_pages(filename, content)
    return chunk_pages(pages, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP), page_count


async def _rollback_upload(user_id: str, document_id: str, stored_path: str | None) -> None:
    """Undo a failed upload. Each step is independent so one failing does not skip the others
    or hide the original error."""
    steps = [
        ("stored file", lambda: asyncio.to_thread(remove_stored_file, stored_path)),
        ("vectors", lambda: delete_document_chunks(user_id, document_id)),
        ("metadata", lambda: delete_document_and_chunks(document_id, user_id)),
    ]
    for name, step in steps:
        try:
            await step()
        except Exception:  # noqa: BLE001
            logger.exception("Rollback of %s failed for document %s", name, document_id)


# --------------------------------------------------------------------------- auth
@app.post("/register", response_model=UserResponse, status_code=201)
async def register(request: RegisterRequest):
    if await get_user_by_email(request.email) is not None:
        raise HTTPException(status_code=400, detail="Email is already registered.")
    user = await create_user(request.email, request.password)
    return UserResponse(id=user.id, email=user.email, created_at=iso_utc(user.created_at))


@app.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    user = await authenticate_user(request.email, request.password)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return TokenResponse(access_token=create_access_token(user_id=user.id, email=user.email))


@app.get("/health")
def health_check(current_user: User = Depends(get_current_user)):
    return {"status": "ok"}


# --------------------------------------------------------------------------- documents
@app.get("/documents", response_model=DocumentsResponse)
async def get_documents(current_user: User = Depends(get_current_user)):
    return DocumentsResponse(documents=await list_recent_documents(current_user.id, limit=100))


@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    filename = file.filename or "upload"
    try:
        validate_extension(filename)
    except UnsupportedFileError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    if await count_documents_for_user(current_user.id) >= MAX_DOCUMENTS:
        raise HTTPException(status_code=400, detail=f"Maximum limit of {MAX_DOCUMENTS} documents reached.")

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"File is larger than {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.")

    try:
        chunks, page_count = await asyncio.to_thread(_prepare_chunks, filename, content)
    except UnsupportedFileError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    if not chunks:
        raise HTTPException(status_code=400, detail="No text chunks could be generated from this file.")

    document_id = str(uuid.uuid4())
    stored_path = None
    try:
        stored_path = await asyncio.to_thread(save_upload_file, document_id, filename, content)
        await add_document_chunks(user_id=current_user.id, document_id=document_id, filename=filename, chunks=chunks)
        await save_document_and_chunks(
            document_id=document_id,
            user_id=current_user.id,
            filename=filename,
            stored_path=stored_path,
            file_size_bytes=len(content),
            page_count=page_count,
            chunks=[chunk.text for chunk in chunks],
        )
    except Exception:
        # roll back every store so a failed upload leaves nothing half-indexed
        await _rollback_upload(current_user.id, document_id, stored_path)
        raise

    return UploadResponse(
        message="File uploaded and processed successfully.",
        processed_files=[filename],
        total_chunks=len(chunks),
        document_id=document_id,
    )


@app.delete("/documents/{document_id}", status_code=204)
async def delete_document(document_id: str, current_user: User = Depends(get_current_user)):
    document = await get_document_for_user(document_id, current_user.id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    await delete_document_chunks(current_user.id, document_id)
    await delete_document_and_chunks(document_id, current_user.id)
    remove_stored_file(document.stored_path)
    return Response(status_code=204)


# --------------------------------------------------------------------------- chat
@app.get("/chat")
def chat_info(current_user: User = Depends(get_current_user)):
    return {"message": 'Use POST /chat with a JSON body: {"question": "your question here"}'}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, current_user: User = Depends(get_current_user)):
    if await count_documents_for_user(current_user.id) == 0:
        return ChatResponse(answer=NO_DOCUMENTS_ANSWER, sources=[], grounded=False)

    document_id = request.selected_document_id
    if document_id and not await document_exists_for_user(document_id, current_user.id):
        document_id = None  # unknown/foreign id: fall back to searching all of the user's documents

    chunks = await retrieve_relevant_chunks(request.question, user_id=current_user.id, document_id=document_id)
    try:
        answer = await generate_answer(request.question, chunks)
    except ChatProviderError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    # The model can still decline when the retrieved passages turn out not to contain the answer.
    declined = NOT_IN_CONTEXT_ANSWER.lower().rstrip(".") in answer.lower()
    sources = [] if declined else [chunk.to_dict() for chunk in chunks]
    await save_exchange(
        user_id=current_user.id,
        document_id=document_id,
        question=request.question,
        answer=answer,
        sources=sources,
    )
    return ChatResponse(answer=answer, sources=sources, grounded=bool(sources))


@app.get("/chat/history", response_model=ChatHistoryResponse)
async def get_chat_history(current_user: User = Depends(get_current_user)):
    return ChatHistoryResponse(messages=await list_history(current_user.id))


@app.delete("/chat/history", status_code=204)
async def delete_chat_history(current_user: User = Depends(get_current_user)):
    await clear_history(current_user.id)
    return Response(status_code=204)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
