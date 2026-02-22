from pydantic import BaseModel
from typing import List, Optional

class ChatRequest(BaseModel):
    question: str
    selected_document_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    chunks: Optional[List[str]] = None

class UploadResponse(BaseModel):
    message: str
    processed_files: List[str]
    total_chunks: int
    document_id: str


class DocumentInfo(BaseModel):
    id: str
    filename: str
    file_size_bytes: int
    page_count: int
    chunk_count: int
    created_at: str


class DocumentsResponse(BaseModel):
    documents: List[DocumentInfo]
