import hashlib
import re
import numpy as np

EMBEDDING_DIMENSION = 512
TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9]+")


def _tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


async def get_embedding(text: str) -> list[float]:
    """
    Generates a local hash-based embedding so uploads work without paid embedding APIs.
    """
    vector = np.zeros(EMBEDDING_DIMENSION, dtype=float)
    tokens = _tokenize(text)

    if not tokens:
        return vector.tolist()

    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:2], "big") % EMBEDDING_DIMENSION
        sign = 1.0 if digest[2] % 2 == 0 else -1.0
        vector[index] += sign

    norm = np.linalg.norm(vector)
    if norm > 0:
        vector /= norm

    return vector.tolist()
