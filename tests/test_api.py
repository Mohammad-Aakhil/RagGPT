"""Live JWT-authenticated API tests for the myGPT backend."""

from __future__ import annotations

import os
import uuid
from typing import Any

import httpx
import pytest
import pytest_asyncio


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_TIMEOUT_SECONDS = float(os.getenv("API_TIMEOUT_SECONDS", "60"))


def make_test_pdf_bytes(text: str) -> bytes:
    """Build a small valid PDF with extractable text."""
    stream = f"BT\n/F1 18 Tf\n72 100 Td\n({text}) Tj\nET\n".encode("latin-1")
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        b"4 0 obj\n<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"endstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode())
    return bytes(pdf)


def auth_headers(token: str) -> dict[str, str]:
    """Return bearer headers for a valid JWT."""
    return {"Authorization": f"Bearer {token}"}


async def register_user(client: httpx.AsyncClient, *, email: str, password: str = "secret123") -> httpx.Response:
    """Register one user against the live API."""
    return await client.post("/register", json={"email": email, "password": password})


async def login_user(client: httpx.AsyncClient, *, email: str, password: str = "secret123") -> httpx.Response:
    """Log one user in against the live API."""
    return await client.post("/login", json={"email": email, "password": password})


async def upload_pdf(
    client: httpx.AsyncClient,
    *,
    token: str,
    text: str,
    filename: str | None = None,
    content_type: str = "application/pdf",
) -> httpx.Response:
    """Upload one small PDF to the live API."""
    files = {
        "file": (
            filename or f"test-{uuid.uuid4()}.pdf",
            make_test_pdf_bytes(text),
            content_type,
        )
    }
    return await client.post("/upload", headers=auth_headers(token), files=files)


def skip_if_chat_provider_unavailable(response: httpx.Response) -> None:
    """Skip answer-generation tests when the external provider is unavailable."""
    if response.status_code != 500:
        return
    detail = response.json().get("detail", "")
    fragments = ["openrouter", "configured chat models failed", "timeout", "connection", "dns"]
    if any(fragment in detail.lower() for fragment in fragments):
        pytest.skip(f"Chat provider unavailable in this environment: {detail}")


@pytest_asyncio.fixture
async def api_client():
    """Provide an async HTTP client for the configured API base URL."""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=API_TIMEOUT_SECONDS) as client:
        yield client


@pytest_asyncio.fixture(scope="session")
async def registered_user() -> dict[str, str]:
    """Create one reusable user account for the session."""
    email = f"user-{uuid.uuid4()}@example.com"
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=API_TIMEOUT_SECONDS) as client:
        response = await register_user(client, email=email)
        response.raise_for_status()
    return {"email": email, "password": "secret123"}


@pytest_asyncio.fixture(scope="session")
async def registered_user_token(registered_user: dict[str, str]) -> str:
    """Log the reusable user in and return its JWT."""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=API_TIMEOUT_SECONDS) as client:
        response = await login_user(client, email=registered_user["email"], password=registered_user["password"])
        response.raise_for_status()
        return response.json()["access_token"]


@pytest_asyncio.fixture(scope="session")
async def second_user() -> dict[str, str]:
    """Create another user to verify per-user isolation behavior."""
    email = f"user-{uuid.uuid4()}@example.com"
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=API_TIMEOUT_SECONDS) as client:
        response = await register_user(client, email=email)
        response.raise_for_status()
    return {"email": email, "password": "secret123"}


@pytest_asyncio.fixture(scope="session")
async def second_user_token(second_user: dict[str, str]) -> str:
    """Log the second reusable user in and return its JWT."""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=API_TIMEOUT_SECONDS) as client:
        response = await login_user(client, email=second_user["email"], password=second_user["password"])
        response.raise_for_status()
        return response.json()["access_token"]


@pytest_asyncio.fixture(scope="session")
async def uploaded_document(registered_user_token: str) -> dict[str, Any]:
    """Upload one reusable document for the primary test user."""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=API_TIMEOUT_SECONDS) as client:
        response = await upload_pdf(
            client,
            token=registered_user_token,
            text="myGPT uploads PDFs, chunks document text, stores embeddings, and answers questions using retrieved context.",
            filename=f"session-doc-{uuid.uuid4()}.pdf",
        )
        response.raise_for_status()
        return response.json()


@pytest.mark.asyncio
async def test_register_valid_user(api_client: httpx.AsyncClient) -> None:
    """Registering a fresh user should return a created user payload."""
    email = f"register-{uuid.uuid4()}@example.com"
    response = await register_user(api_client, email=email)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == email.lower()
    assert isinstance(body["id"], str)
    assert isinstance(body["created_at"], str)


@pytest.mark.asyncio
async def test_register_duplicate_email_returns_400(api_client: httpx.AsyncClient, registered_user: dict[str, str]) -> None:
    """Registering the same email twice should fail."""
    response = await register_user(api_client, email=registered_user["email"])
    assert response.status_code == 400
    assert response.json()["detail"] == "Email is already registered."


@pytest.mark.asyncio
async def test_register_missing_password_returns_422(api_client: httpx.AsyncClient) -> None:
    """Register should fail when the password field is missing."""
    response = await api_client.post("/register", json={"email": f"missing-pass-{uuid.uuid4()}@example.com"})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_invalid_email_returns_422(api_client: httpx.AsyncClient) -> None:
    """Register should fail for an invalid email format."""
    response = await api_client.post("/register", json={"email": "not-an-email", "password": "secret123"})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_valid_user_returns_access_token(
    api_client: httpx.AsyncClient, registered_user: dict[str, str]
) -> None:
    """Logging in with correct credentials should return a bearer token."""
    response = await login_user(api_client, email=registered_user["email"], password=registered_user["password"])
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["access_token"], str)
    assert body["access_token"]
    assert body["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_password_returns_401(
    api_client: httpx.AsyncClient, registered_user: dict[str, str]
) -> None:
    """Logging in with a wrong password should be rejected."""
    response = await login_user(api_client, email=registered_user["email"], password="wrongpass")
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


@pytest.mark.asyncio
async def test_login_unknown_email_returns_401(api_client: httpx.AsyncClient) -> None:
    """Logging in with an unknown email should be rejected."""
    response = await login_user(api_client, email=f"unknown-{uuid.uuid4()}@example.com", password="secret123")
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


@pytest.mark.asyncio
async def test_health_unauthorized_without_token(api_client: httpx.AsyncClient) -> None:
    """Protected health route should reject requests without a token."""
    response = await api_client.get("/health")
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated."


@pytest.mark.asyncio
async def test_health_unauthorized_with_invalid_token(api_client: httpx.AsyncClient) -> None:
    """Protected routes should reject malformed bearer tokens."""
    response = await api_client.get("/health", headers=auth_headers("not-a-real-token"))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid authentication token."


@pytest.mark.asyncio
async def test_health_authorized_with_valid_token(api_client: httpx.AsyncClient, registered_user_token: str) -> None:
    """Protected health route should work for a logged-in user."""
    response = await api_client.get("/health", headers=auth_headers(registered_user_token))
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_documents_authorized_returns_list(api_client: httpx.AsyncClient, registered_user_token: str) -> None:
    """Documents endpoint should return a list wrapper for an authenticated user."""
    response = await api_client.get("/documents", headers=auth_headers(registered_user_token))
    assert response.status_code == 200
    body = response.json()
    assert "documents" in body
    assert isinstance(body["documents"], list)


@pytest.mark.asyncio
async def test_documents_are_isolated_per_user(api_client: httpx.AsyncClient, second_user_token: str) -> None:
    """A second user should start with an empty document list."""
    response = await api_client.get("/documents", headers=auth_headers(second_user_token))
    assert response.status_code == 200
    assert response.json()["documents"] == []


@pytest.mark.asyncio
async def test_chat_info_requires_auth(api_client: httpx.AsyncClient) -> None:
    """GET /chat should reject unauthenticated access."""
    response = await api_client.get("/chat")
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated."


@pytest.mark.asyncio
async def test_chat_info_returns_usage_message_with_token(
    api_client: httpx.AsyncClient, registered_user_token: str
) -> None:
    """GET /chat should return its usage message when authenticated."""
    response = await api_client.get("/chat", headers=auth_headers(registered_user_token))
    assert response.status_code == 200
    assert "Use POST /chat" in response.json()["message"]


@pytest.mark.asyncio
async def test_upload_missing_file_returns_422_with_auth(
    api_client: httpx.AsyncClient, registered_user_token: str
) -> None:
    """Upload should fail validation when the file field is missing."""
    response = await api_client.post("/upload", headers=auth_headers(registered_user_token), files={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_upload_rejects_non_pdf_with_auth(api_client: httpx.AsyncClient, registered_user_token: str) -> None:
    """Upload should reject non-PDF files even when authenticated."""
    files = {"file": ("bad.txt", b"plain text", "text/plain")}
    response = await api_client.post("/upload", headers=auth_headers(registered_user_token), files=files)
    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are supported."


@pytest.mark.asyncio
async def test_upload_valid_pdf_with_auth_returns_success(
    api_client: httpx.AsyncClient, registered_user_token: str
) -> None:
    """Uploading a valid PDF with a bearer token should succeed."""
    response = await upload_pdf(
        api_client,
        token=registered_user_token,
        text="A happy-path upload used to confirm authenticated PDF ingestion.",
        filename=f"happy-upload-{uuid.uuid4()}.pdf",
    )
    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "File uploaded and processed successfully."
    assert body["total_chunks"] >= 1
    assert isinstance(body["document_id"], str)


@pytest.mark.asyncio
async def test_documents_include_uploaded_document(
    api_client: httpx.AsyncClient,
    registered_user_token: str,
    uploaded_document: dict[str, Any],
) -> None:
    """The uploaded fixture document should appear in the authenticated user's list."""
    response = await api_client.get("/documents", headers=auth_headers(registered_user_token))
    assert response.status_code == 200
    documents = response.json()["documents"]
    matching = next(item for item in documents if item["id"] == uploaded_document["document_id"])
    assert matching["filename"] == uploaded_document["processed_files"][0]
    assert matching["chunk_count"] >= 1


@pytest.mark.asyncio
async def test_chat_missing_question_returns_422_with_auth(
    api_client: httpx.AsyncClient, registered_user_token: str
) -> None:
    """POST /chat should fail validation when the question field is missing."""
    response = await api_client.post("/chat", headers=auth_headers(registered_user_token), json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_chat_no_documents_returns_empty_state_message(
    api_client: httpx.AsyncClient, second_user_token: str
) -> None:
    """An authenticated user with no documents should get the no-documents answer."""
    response = await api_client.post(
        "/chat",
        headers=auth_headers(second_user_token),
        json={"question": "What is in my knowledge base?"},
    )
    assert response.status_code == 200
    assert response.json()["answer"] == "No documents uploaded yet. Please upload a PDF first."


@pytest.mark.asyncio
async def test_chat_happy_path_returns_answer_and_chunks(
    api_client: httpx.AsyncClient,
    registered_user_token: str,
    uploaded_document: dict[str, Any],
) -> None:
    """Chat should return an answer and sources for a user with indexed documents."""
    response = await api_client.post(
        "/chat",
        headers=auth_headers(registered_user_token),
        json={"question": "What does myGPT do?"},
    )
    skip_if_chat_provider_unavailable(response)
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["answer"], str)
    assert body["answer"]
    assert isinstance(body.get("chunks"), list)
    assert len(body["chunks"]) >= 1


@pytest.mark.asyncio
async def test_chat_with_selected_document_id_returns_answer(
    api_client: httpx.AsyncClient,
    registered_user_token: str,
    uploaded_document: dict[str, Any],
) -> None:
    """Chat should accept a valid selected_document_id for the current user."""
    response = await api_client.post(
        "/chat",
        headers=auth_headers(registered_user_token),
        json={
            "question": "Summarize the uploaded document.",
            "selected_document_id": uploaded_document["document_id"],
        },
    )
    skip_if_chat_provider_unavailable(response)
    assert response.status_code == 200
    assert isinstance(response.json()["answer"], str)


@pytest.mark.asyncio
async def test_chat_with_invalid_selected_document_id_falls_back_without_error(
    api_client: httpx.AsyncClient,
    registered_user_token: str,
) -> None:
    """Unknown selected_document_id values should not crash the chat endpoint."""
    response = await api_client.post(
        "/chat",
        headers=auth_headers(registered_user_token),
        json={
            "question": "Explain the indexed project.",
            "selected_document_id": str(uuid.uuid4()),
        },
    )
    skip_if_chat_provider_unavailable(response)
    assert response.status_code == 200
    assert isinstance(response.json()["answer"], str)
