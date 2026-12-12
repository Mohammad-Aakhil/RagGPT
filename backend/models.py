from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    selected_document_id: Optional[str] = None


class SourceChunk(BaseModel):
    document_id: str
    filename: str
    page: int
    chunk_index: int
    text: str
    score: float = Field(description="Cosine similarity between the question and this chunk (0-1).")


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceChunk] = []
    grounded: bool = Field(
        default=False,
        description="True when the answer was generated from retrieved document context.",
    )


class ChatHistoryMessage(BaseModel):
    id: str
    role: str
    content: str
    document_id: Optional[str] = None
    sources: List[SourceChunk] = []
    created_at: str


class ChatHistoryResponse(BaseModel):
    messages: List[ChatHistoryMessage]


class UploadResponse(BaseModel):
    message: str
    processed_files: List[str]
    total_chunks: int
    document_id: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: str
    email: EmailStr
    created_at: str


class DocumentInfo(BaseModel):
    id: str
    filename: str
    file_size_bytes: int
    page_count: int
    chunk_count: int
    created_at: str


class DocumentsResponse(BaseModel):
    documents: List[DocumentInfo]
