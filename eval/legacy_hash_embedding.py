"""The ORIGINAL RagGPT embedding, kept only as the evaluation baseline. Not used by the app.

Each token is SHA-256 hashed into one of 512 buckets (a signed bag-of-words). Two texts are only
similar if they share literal tokens, so paraphrased questions cannot find the right chunk.
"""

import hashlib
import re

import numpy as np

from backend.services.embeddings.base import EmbeddingProvider

_TOKEN = re.compile(r"[a-zA-Z0-9]+")
_DIMENSION = 512


def _hash_embed(text: str) -> list[float]:
    vector = np.zeros(_DIMENSION, dtype=float)
    for token in (t.lower() for t in _TOKEN.findall(text)):
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        vector[int.from_bytes(digest[:2], "big") % _DIMENSION] += 1.0 if digest[2] % 2 == 0 else -1.0
    norm = np.linalg.norm(vector)
    return (vector / norm if norm > 0 else vector).tolist()


class LegacyHashProvider(EmbeddingProvider):
    name = "legacy-hash"
    model = "sha256-bag-of-words-512"

    @property
    def dimension(self) -> int:
        return _DIMENSION

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [_hash_embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return _hash_embed(text)
