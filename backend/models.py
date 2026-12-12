from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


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
