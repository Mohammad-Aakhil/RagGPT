"""Grounded answer generation over retrieved chunks, via OpenRouter with model fallback."""

from __future__ import annotations

import asyncio
import logging
from typing import Sequence

import requests

from backend import config
from backend.services.rag_service import RetrievedChunk

logger = logging.getLogger(__name__)

NO_CONTEXT_ANSWER = (
    "I couldn't find anything in your documents that answers this question, so I won't guess. "
    "Try rephrasing it, or upload a document that covers this topic."
)
NOT_IN_CONTEXT_ANSWER = "I don't know based on your documents."

SYSTEM_PROMPT = f"""You are RagGPT, an assistant that answers questions about the user's own documents.
You are given numbered context passages retrieved from those documents.

Rules:
1. Answer ONLY with facts stated in the context passages. Never use outside knowledge, and never guess.
2. Cite the passages you used with their numbers in square brackets, e.g. [1] or [2][3].
3. If the passages do not contain the answer, reply exactly: "{NOT_IN_CONTEXT_ANSWER}"
4. Be concise and direct."""


class ChatProviderError(RuntimeError):
    """The language model could not produce an answer. The message is safe to show to users."""


def build_messages(question: str, chunks: Sequence[RetrievedChunk]) -> list[dict[str, str]]:
    passages = "\n\n".join(
        f"[{number}] ({chunk.filename}, page {chunk.page})\n{chunk.text}" for number, chunk in enumerate(chunks, start=1)
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context passages:\n\n{passages}\n\nQuestion: {question}"},
    ]


def _call_model(model: str, messages: list[dict[str, str]]) -> str:
    response = requests.post(
        config.OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": config.OPENROUTER_SITE_URL,
            "X-Title": config.OPENROUTER_APP_NAME,
        },
        json={"model": model, "messages": messages, "temperature": 0.1},
        timeout=config.OPENROUTER_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    content = (response.json()["choices"][0]["message"].get("content") or "").strip()
    if not content:
        raise ValueError("empty response")
    return content


def _describe(error: Exception) -> str:
    if isinstance(error, requests.Timeout):
        return "timed out"
    if isinstance(error, requests.HTTPError) and error.response is not None:
        status = error.response.status_code
        if status == 429:
            return "rate limited"
        if status in (401, 403):
            return "rejected the API key"
        if status == 402:
            return "out of credits"
        return f"HTTP {status}"
    if isinstance(error, requests.ConnectionError):
        return "could not connect"
    if isinstance(error, (KeyError, IndexError, ValueError)):
        return "returned an unusable response"
    return type(error).__name__


async def generate_answer(question: str, chunks: Sequence[RetrievedChunk]) -> str:
    """Answer strictly from `chunks`. Without relevant chunks, refuse instead of calling the LLM."""
    if not chunks:
        return NO_CONTEXT_ANSWER
    if not config.OPENROUTER_API_KEY:
        raise ChatProviderError("The answer service is not configured: set OPENROUTER_API_KEY in backend/.env.")

    messages = build_messages(question, chunks)
    failures: list[str] = []
    for model in config.OPENROUTER_CHAT_MODELS:
        try:
            return await asyncio.to_thread(_call_model, model, messages)
        except Exception as error:  # noqa: BLE001 - every failure means "try the next model"
            reason = _describe(error)
            logger.warning("Chat model %s failed: %s", model, reason)
            failures.append(f"{model} {reason}")
            if isinstance(error, requests.HTTPError) and reason == "rejected the API key":
                break  # same key for every model: retrying cannot help
    raise ChatProviderError(
        "The language model is unavailable right now (" + "; ".join(failures) + "). "
        "Your documents were searched successfully; please try again in a minute."
    )
