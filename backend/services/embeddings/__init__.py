"""Embedding providers. Pick one with EMBEDDING_PROVIDER / EMBEDDING_MODEL.

There is deliberately no "fallback" provider: if the configured model cannot load, uploads and
searches fail loudly instead of quietly mixing in vectors from a different embedding space.
"""

from __future__ import annotations

from backend import config

from .base import EmbeddingError, EmbeddingProvider
from .fastembed_provider import FastEmbedProvider

__all__ = ["EmbeddingError", "EmbeddingProvider", "build_provider", "get_provider", "set_provider"]

_provider: EmbeddingProvider | None = None


def build_provider(name: str | None = None, model: str | None = None) -> EmbeddingProvider:
    name = (name or config.EMBEDDING_PROVIDER).lower()
    model = model or config.EMBEDDING_MODEL
    if name == "fastembed":
        return FastEmbedProvider(
            model,
            query_prefix=config.EMBEDDING_QUERY_PREFIX,
            cache_dir=config.EMBEDDING_CACHE_DIR,
        )
    raise EmbeddingError(f"Unknown EMBEDDING_PROVIDER '{name}'. Supported: fastembed.")


def get_provider() -> EmbeddingProvider:
    global _provider
    if _provider is None:
        _provider = build_provider()
    return _provider


def set_provider(provider: EmbeddingProvider | None) -> None:
    """Swap the process-wide provider (used by tests and the evaluation harness)."""
    global _provider
    _provider = provider
