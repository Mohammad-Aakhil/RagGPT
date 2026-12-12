"""API tests, run in-process against the FastAPI app (no server, no network, no real models)."""

from __future__ import annotations

import os
import subprocess
import sys
import uuid
from pathlib import Path

import httpx
import pytest
import pytest_asyncio
import requests

from backend.db.session import init_database
from backend.main import NO_DOCUMENTS_ANSWER, app
from backend.services import chat_service
from backend.services.chat_service import NO_CONTEXT_ANSWER
from backend.services.document_service import get_document_for_user

REPO_ROOT = Path(__file__).resolve().parents[1]
HANDBOOK_TEXT = (
    "Employees receive 25 days of paid annual leave each year.\n\n"
    "A lost laptop must be reported to the IT desk within 24 hours.\n\n"
    "The cafeteria serves lunch from noon until two."
)


def make_test_pdf_bytes(text: str) -> bytes:
    """Build a small valid one-page PDF with extractable text."""
    stream = f"BT\n/F1 12 Tf\n40 100 Td\n({text}) Tj\nET\n".encode("latin-1")
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 900 144] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        b"4 0 obj\n<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"endstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for offset in offsets:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(pdf)


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


# ------------------------------------------------------------------ fixtures
@pytest_asyncio.fixture(scope="session")
async def client(app_store):
    await init_database()  # the ASGI transport does not run the lifespan hook
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as http:
        yield http


async def new_user(client) -> tuple[str, str]:
    """Register + log in a fresh user. Returns (email, token)."""
    email = f"user-{uuid.uuid4().hex[:10]}@example.com"
    assert (await client.post("/register", json={"email": email, "password": "secret123"})).status_code == 201
    login = await client.post("/login", json={"email": email, "password": "secret123"})
    return email, login.json()["access_token"]


async def upload(client, token, *, name="handbook.txt", data: bytes | None = None, content_type="text/plain"):
    data = HANDBOOK_TEXT.encode() if data is None else data
    return await client.post("/upload", headers=auth(token), files={"file": (name, data, content_type)})


@pytest.fixture
def llm(monkeypatch):
    """Replace the OpenRouter call; records every prompt it receives."""
    calls: list[tuple[str, list]] = []

    def fake(model, messages):
        calls.append((model, messages))
        return "You get 25 days of paid leave per year [1]."

    monkeypatch.setattr(chat_service, "_call_model", fake)
    return calls


# ------------------------------------------------------------------ config / startup
def test_app_refuses_to_start_without_jwt_secret():
    env = {**os.environ, "JWT_SECRET_KEY": ""}
    result = subprocess.run(
        [sys.executable, "-c", "import backend.config"], cwd=REPO_ROOT, env=env, capture_output=True, text=True
    )
    assert result.returncode != 0
    assert "JWT_SECRET_KEY is not set" in result.stderr


# ------------------------------------------------------------------ auth
async def test_register_valid_user(client):
    email = f"Register-{uuid.uuid4().hex[:8]}@Example.com"
    response = await client.post("/register", json={"email": email, "password": "secret123"})
    assert response.status_code == 201
    assert response.json()["email"] == email.lower()


async def test_register_duplicate_email_returns_400(client):
    email, _ = await new_user(client)
    response = await client.post("/register", json={"email": email, "password": "secret123"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Email is already registered."


@pytest.mark.parametrize(
    "payload",
    [{"email": "missing-pass@example.com"}, {"email": "not-an-email", "password": "secret123"},
     {"email": "short@example.com", "password": "123"}],
)
async def test_register_validation_errors_return_422(client, payload):
    assert (await client.post("/register", json=payload)).status_code == 422


async def test_login_wrong_password_and_unknown_email_return_401(client):
    email, _ = await new_user(client)
    for body in ({"email": email, "password": "wrongpass"}, {"email": "nobody@example.com", "password": "secret123"}):
        response = await client.post("/login", json=body)
        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password."


async def test_protected_routes_reject_missing_or_invalid_tokens(client):
    assert (await client.get("/health")).json()["detail"] == "Not authenticated."
    response = await client.get("/documents", headers=auth("not-a-real-token"))
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid authentication token."


async def test_health_with_valid_token(client):
    _, token = await new_user(client)
    assert (await client.get("/health", headers=auth(token))).json() == {"status": "ok"}


# ------------------------------------------------------------------ upload + documents
async def test_upload_pdf_is_indexed_with_page_metadata(client, app_store):
    _, token = await new_user(client)
    response = await upload(
        client, token, name="policy.pdf", content_type="application/pdf",
        data=make_test_pdf_bytes("Employees receive 25 days of paid annual leave each year."),
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["total_chunks"] == 1
    hits = app_store.search("vacation", user_id=app_store.collection.get(ids=[f"{body['document_id']}:0"])["metadatas"][0]["user_id"], threshold=0)
    assert hits[0].filename == "policy.pdf" and hits[0].page == 1


async def test_upload_txt_goes_through_same_pipeline(client, app_store):
    _, token = await new_user(client)
    response = await upload(client, token)
    assert response.status_code == 200, response.text
    document_id = response.json()["document_id"]
    documents = (await client.get("/documents", headers=auth(token))).json()["documents"]
    assert [d["id"] for d in documents] == [document_id]
    assert documents[0]["chunk_count"] == response.json()["total_chunks"] == app_store.count(
        app_store.collection.get(ids=[f"{document_id}:0"])["metadatas"][0]["user_id"], document_id
    )


@pytest.mark.parametrize(
    ("name", "data", "detail"),
    [
        ("notes.docx", b"PK..", "Unsupported file type"),
        ("empty.txt", b"   ", "Could not extract any text"),
        ("broken.pdf", b"%PDF-1.4 not really", "Could not read this PDF"),
    ],
)
async def test_upload_rejects_bad_files_with_400(client, name, data, detail):
    _, token = await new_user(client)
    response = await upload(client, token, name=name, data=data, content_type="application/octet-stream")
    assert response.status_code == 400
    assert detail in response.json()["detail"]
    assert (await client.get("/documents", headers=auth(token))).json()["documents"] == []


async def test_upload_missing_file_returns_422(client):
    _, token = await new_user(client)
    assert (await client.post("/upload", headers=auth(token), files={})).status_code == 422


async def test_documents_are_isolated_per_user(client):
    _, token_a = await new_user(client)
    _, token_b = await new_user(client)
    await upload(client, token_a)
    assert (await client.get("/documents", headers=auth(token_b))).json()["documents"] == []


async def test_delete_document_removes_sqlite_row_vectors_and_file(client, app_store):
    _, token = await new_user(client)
    document_id = (await upload(client, token)).json()["document_id"]
    user_id = app_store.collection.get(ids=[f"{document_id}:0"])["metadatas"][0]["user_id"]
    stored_path = (await get_document_for_user(document_id, user_id)).stored_path
    assert app_store.count(user_id, document_id) > 0 and Path(stored_path).exists()

    response = await client.delete(f"/documents/{document_id}", headers=auth(token))

    assert response.status_code == 204
    assert app_store.count(user_id, document_id) == 0
    assert await get_document_for_user(document_id, user_id) is None
    assert not Path(stored_path).exists()
    assert (await client.get("/documents", headers=auth(token))).json()["documents"] == []


async def test_cannot_delete_another_users_document(client, app_store):
    _, owner = await new_user(client)
    _, intruder = await new_user(client)
    document_id = (await upload(client, owner)).json()["document_id"]
    assert (await client.delete(f"/documents/{document_id}", headers=auth(intruder))).status_code == 404
    assert len((await client.get("/documents", headers=auth(owner))).json()["documents"]) == 1


# ------------------------------------------------------------------ chat
async def test_chat_without_documents_returns_empty_state(client, llm):
    _, token = await new_user(client)
    response = await client.post("/chat", headers=auth(token), json={"question": "What is in my knowledge base?"})
    assert response.status_code == 200
    assert response.json()["answer"] == NO_DOCUMENTS_ANSWER
    assert llm == []


async def test_chat_answers_from_retrieved_sources(client, llm):
    _, token = await new_user(client)
    await upload(client, token)
    response = await client.post("/chat", headers=auth(token), json={"question": "How many vacation days do I get?"})
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["grounded"] is True
    assert body["answer"].startswith("You get 25 days")
    top = body["sources"][0]
    assert top["filename"] == "handbook.txt" and top["page"] == 1
    assert "25 days of paid annual leave" in top["text"]
    assert 0.3 <= top["score"] <= 1.0
    prompt = llm[0][1][1]["content"]
    assert "[1] (handbook.txt, page 1)" in prompt and "25 days" in prompt


async def test_chat_with_no_relevant_context_says_it_does_not_know(client, llm):
    _, token = await new_user(client)
    await upload(client, token)
    response = await client.post("/chat", headers=auth(token), json={"question": "Who won the football world cup?"})
    assert response.status_code == 200
    assert response.json() == {"answer": NO_CONTEXT_ANSWER, "sources": [], "grounded": False}
    assert llm == []  # nothing relevant -> the LLM is never asked to improvise


async def test_model_declining_is_reported_as_ungrounded(client, monkeypatch):
    _, token = await new_user(client)
    await upload(client, token)
    monkeypatch.setattr(chat_service, "_call_model", lambda *_: "I don't know based on your documents.")
    body = (await client.post("/chat", headers=auth(token), json={"question": "How many vacation days?"})).json()
    assert body == {"answer": "I don't know based on your documents.", "sources": [], "grounded": False}


async def test_chat_selected_document_filters_and_unknown_id_falls_back(client, llm):
    _, token = await new_user(client)
    first = (await upload(client, token)).json()["document_id"]
    await upload(client, token, name="other.txt", data=b"A lost laptop must be reported quickly to security.")
    scoped = await client.post("/chat", headers=auth(token), json={"question": "lost laptop", "selected_document_id": first})
    assert {s["document_id"] for s in scoped.json()["sources"]} == {first}
    fallback = await client.post(
        "/chat", headers=auth(token), json={"question": "lost laptop", "selected_document_id": str(uuid.uuid4())}
    )
    assert fallback.status_code == 200 and len({s["document_id"] for s in fallback.json()["sources"]}) == 2


async def test_chat_provider_outage_returns_readable_503(client, monkeypatch):
    _, token = await new_user(client)
    await upload(client, token)

    def down(model, _messages):
        raise requests.Timeout()

    monkeypatch.setattr(chat_service, "_call_model", down)
    response = await client.post("/chat", headers=auth(token), json={"question": "How many vacation days?"})
    assert response.status_code == 503
    assert "primary/model timed out; fallback/model timed out" in response.json()["detail"]


async def test_chat_validation(client):
    _, token = await new_user(client)
    assert (await client.post("/chat", headers=auth(token), json={})).status_code == 422
    assert (await client.post("/chat", headers=auth(token), json={"question": ""})).status_code == 422
    assert "Use POST /chat" in (await client.get("/chat", headers=auth(token))).json()["message"]


async def test_chat_history_is_saved_per_user_and_can_be_cleared(client, llm):
    _, token = await new_user(client)
    _, other = await new_user(client)
    await upload(client, token)
    await client.post("/chat", headers=auth(token), json={"question": "How many vacation days do I get?"})

    history = (await client.get("/chat/history", headers=auth(token))).json()["messages"]
    assert [m["role"] for m in history] == ["user", "assistant"]
    assert history[0]["content"] == "How many vacation days do I get?"
    assert history[1]["sources"][0]["filename"] == "handbook.txt"
    assert (await client.get("/chat/history", headers=auth(other))).json()["messages"] == []

    assert (await client.delete("/chat/history", headers=auth(token))).status_code == 204
    assert (await client.get("/chat/history", headers=auth(token))).json()["messages"] == []


async def test_timestamps_carry_utc_offset(client):
    """SQLite returns naive datetimes; the API must still say they are UTC or browsers show local time."""
    _, token = await new_user(client)
    await upload(client, token)
    created = (await client.get("/documents", headers=auth(token))).json()["documents"][0]["created_at"]
    assert created.endswith("+00:00")


async def test_upload_with_unsafe_filename_is_stored_safely(client, app_store):
    _, token = await new_user(client)
    response = await upload(client, token, name="quarterly: draft <v2>?.txt")
    assert response.status_code == 200, response.text
    document_id = response.json()["document_id"]
    assert response.json()["processed_files"] == ["quarterly: draft <v2>?.txt"]  # display name is kept
    user_id = app_store.collection.get(ids=[f"{document_id}:0"])["metadatas"][0]["user_id"]
    stored = Path((await get_document_for_user(document_id, user_id)).stored_path)
    assert stored.exists() and stored.name == f"{document_id}__quarterly__draft__v2__.txt"


async def test_unexpected_errors_return_json_500_with_cors_headers(client, monkeypatch):
    from backend import main

    async def boom(*_args, **_kwargs):
        raise RuntimeError("internal detail that must not leak")

    monkeypatch.setattr(main, "list_recent_documents", boom)
    _, token = await new_user(client)
    response = await client.get("/documents", headers={**auth(token), "Origin": "http://localhost:5173"})
    assert response.status_code == 500
    assert response.json() == {"detail": "Something went wrong on the server. Please try again."}
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
