import pytest
import requests

from backend.services import chat_service
from backend.services.chat_service import (
    NO_CONTEXT_ANSWER,
    ChatProviderError,
    build_messages,
    generate_answer,
)
from backend.services.rag_service import RetrievedChunk

CHUNK = RetrievedChunk(
    id="d:0", text="Employees receive 25 days of paid leave.", document_id="d", filename="handbook.pdf",
    page=4, chunk_index=0, score=0.8,
)


def http_error(status):
    response = requests.Response()
    response.status_code = status
    return requests.HTTPError(response=response)


def test_prompt_numbers_passages_with_file_and_page():
    messages = build_messages("How much leave?", [CHUNK])
    assert "ONLY" in messages[0]["content"]
    assert "[1] (handbook.pdf, page 4)" in messages[1]["content"]
    assert messages[1]["content"].endswith("Question: How much leave?")


async def test_no_context_refuses_without_calling_the_llm(monkeypatch):
    def must_not_be_called(*_args):
        raise AssertionError("LLM was called without context")

    monkeypatch.setattr(chat_service, "_call_model", must_not_be_called)
    assert await generate_answer("Who won the world cup?", []) == NO_CONTEXT_ANSWER


async def test_falls_back_to_next_model_on_timeout(monkeypatch):
    calls = []

    def fake(model, _messages):
        calls.append(model)
        if model == "primary/model":
            raise requests.Timeout()
        return "25 days [1]"

    monkeypatch.setattr(chat_service, "_call_model", fake)
    assert await generate_answer("How much leave?", [CHUNK]) == "25 days [1]"
    assert calls == ["primary/model", "fallback/model"]


async def test_all_models_failing_gives_readable_error(monkeypatch):
    def fake(model, _messages):
        raise http_error(429) if model == "primary/model" else requests.Timeout()

    monkeypatch.setattr(chat_service, "_call_model", fake)
    with pytest.raises(ChatProviderError) as error:
        await generate_answer("How much leave?", [CHUNK])
    assert "primary/model rate limited" in str(error.value)
    assert "fallback/model timed out" in str(error.value)


async def test_invalid_api_key_stops_without_trying_other_models(monkeypatch):
    calls = []

    def fake(model, _messages):
        calls.append(model)
        raise http_error(401)

    monkeypatch.setattr(chat_service, "_call_model", fake)
    with pytest.raises(ChatProviderError, match="rejected the API key"):
        await generate_answer("How much leave?", [CHUNK])
    assert calls == ["primary/model"]


async def test_missing_api_key_is_reported(monkeypatch):
    monkeypatch.setattr(chat_service.config, "OPENROUTER_API_KEY", "")
    with pytest.raises(ChatProviderError, match="OPENROUTER_API_KEY"):
        await generate_answer("How much leave?", [CHUNK])
