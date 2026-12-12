from __future__ import annotations

from abc import ABC, abstractmethod


class EmbeddingError(RuntimeError):
    """Raised when the embedding backend cannot produce vectors (never silently swallowed)."""


class EmbeddingProvider(ABC):
    """Turns text into L2-normalised vectors.

    Documents and queries are embedded through different methods because many retrieval
    models (BGE, E5, ...) expect an instruction prefix on the query side only.
    Implementations MUST return unit-length vectors so cosine similarity == dot product.
    """

    #: provider family, e.g. "fastembed"
    name: str
    #: model identifier stored alongside the vector index
    model: str

    @property
    @abstractmethod
    def dimension(self) -> int:
        """Length of the vectors this provider returns."""

    @abstractmethod
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed passages for indexing."""

    @abstractmethod
    def embed_query(self, text: str) -> list[float]:
        """Embed a user question for searching."""

    def fingerprint(self) -> dict[str, str | int]:
        """What gets stored in the vector index so a model swap can be detected."""
        return {
            "embedding_provider": self.name,
            "embedding_model": self.model,
            "embedding_dim": self.dimension,
        }
