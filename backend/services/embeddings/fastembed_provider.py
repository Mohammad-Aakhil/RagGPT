from __future__ import annotations

import threading

import numpy as np

from .base import EmbeddingError, EmbeddingProvider


class FastEmbedProvider(EmbeddingProvider):
    """Local ONNX embeddings via `fastembed` (no PyTorch, no API key, works offline after the
    first model download)."""

    name = "fastembed"

    def __init__(self, model: str, *, query_prefix: str = "", cache_dir: str | None = None) -> None:
        self.model = model
        self._query_prefix = query_prefix
        self._cache_dir = cache_dir
        self._engine = None
        self._dimension: int | None = None
        self._lock = threading.Lock()

    def _load(self):
        # Lazy so importing the app (and running the tests) never triggers a model download.
        if self._engine is None:
            with self._lock:
                if self._engine is None:
                    try:
                        from fastembed import TextEmbedding

                        self._engine = TextEmbedding(model_name=self.model, cache_dir=self._cache_dir)
                    except Exception as error:  # noqa: BLE001 - surface any loader failure clearly
                        raise EmbeddingError(
                            f"Could not load embedding model '{self.model}': {error}. "
                            "Check EMBEDDING_MODEL and your internet connection for the first download."
                        ) from error
        return self._engine

    @property
    def dimension(self) -> int:
        if self._dimension is None:
            self._dimension = len(self.embed_query("dimension probe"))
        return self._dimension

    @staticmethod
    def _normalise(vectors) -> list[list[float]]:
        matrix = np.asarray(list(vectors), dtype=np.float32)
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return (matrix / norms).tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        try:
            return self._normalise(self._load().passage_embed(texts))
        except EmbeddingError:
            raise
        except Exception as error:  # noqa: BLE001
            raise EmbeddingError(f"Embedding documents failed: {error}") from error

    def embed_query(self, text: str) -> list[float]:
        try:
            return self._normalise(self._load().embed([self._query_prefix + text]))[0]
        except EmbeddingError:
            raise
        except Exception as error:  # noqa: BLE001
            raise EmbeddingError(f"Embedding query failed: {error}") from error
