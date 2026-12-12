"""Shared test setup. Everything runs offline and in-process:

* a temporary DATA_DIR, so tests never touch backend/data
* a deterministic "concept" embedding provider instead of the real model (no download)
* the LLM call (`chat_service._call_model`) is replaced per test
"""

from __future__ import annotations

import hashlib
import os
import re
import tempfile

# Configuration must be in place before anything imports backend.config.
_TEST_DATA_DIR = tempfile.mkdtemp(prefix="raggpt-tests-")
os.environ.update(
    {
        "DATA_DIR": _TEST_DATA_DIR,
        "SQLITE_DATABASE_URL": f"sqlite+aiosqlite:///{_TEST_DATA_DIR}/test.db".replace("\\", "/"),
        "JWT_SECRET_KEY": "test-secret-key-not-used-anywhere-else",
        "OPENROUTER_API_KEY": "test-openrouter-key",
        "OPENROUTER_CHAT_MODELS": "primary/model,fallback/model",
        "CHUNK_SIZE": "160",
        "CHUNK_OVERLAP": "0",
        "TOP_K": "3",
        "SIMILARITY_THRESHOLD": "0.30",
        "RETRIEVAL_MODE": "dense",
        "MAX_DOCUMENTS": "10",
    }
)

import chromadb  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402
from chromadb.config import Settings  # noqa: E402

from backend.services import embeddings  # noqa: E402
from backend.services.embeddings.base import EmbeddingProvider  # noqa: E402
from backend.services.rag_service import VectorStore, set_store  # noqa: E402

# Words with the same meaning map onto one concept, so the fake model "understands" paraphrases
# the way a real semantic model would, while staying fully deterministic.
SYNONYMS = {
    "vacation": "leave", "holiday": "leave", "holidays": "leave", "pto": "leave", "annual": "leave",
    "laptop": "computer", "notebook": "computer", "device": "computer", "devices": "computer",
    "stolen": "lost", "missing": "lost", "theft": "lost",
    "salary": "pay", "paycheck": "pay", "wage": "pay", "wages": "pay",
    "leaves": "plant", "plants": "plant", "foliage": "plant", "photosynthesis": "plant",
}
STOP = {"the", "a", "an", "of", "to", "do", "i", "is", "my", "how", "many", "what", "be", "must", "per", "in", "get"}
DIMENSION = 256


def concept_vector(text: str) -> list[float]:
    vector = np.zeros(DIMENSION)
    for token in re.findall(r"[a-z0-9]+", text.lower()):
        if token in STOP:
            continue
        concept = SYNONYMS.get(token, token)
        vector[int(hashlib.md5(concept.encode()).hexdigest(), 16) % DIMENSION] += 1.0
    norm = np.linalg.norm(vector)
    return (vector / norm if norm else vector).tolist()


class ConceptProvider(EmbeddingProvider):
    name = "test"

    def __init__(self, model: str = "concept-v1") -> None:
        self.model = model
        self.calls = 0

    @property
    def dimension(self) -> int:
        return DIMENSION

    def embed_documents(self, texts):
        self.calls += 1
        return [concept_vector(text) for text in texts]

    def embed_query(self, text):
        self.calls += 1
        return concept_vector(text)


@pytest.fixture
def provider():
    return ConceptProvider()


@pytest.fixture
def chroma_client(tmp_path):
    return chromadb.PersistentClient(path=str(tmp_path / "chroma"), settings=Settings(anonymized_telemetry=False))


@pytest.fixture
def store(chroma_client, provider):
    vector_store = VectorStore(chroma_client, "test_chunks", provider=provider)
    vector_store.init()
    return vector_store


@pytest.fixture(scope="session")
def app_store():
    """The store the FastAPI app uses during API tests (one per test session)."""
    provider = ConceptProvider()
    embeddings.set_provider(provider)
    client = chromadb.PersistentClient(path=os.path.join(_TEST_DATA_DIR, "vector_db"), settings=Settings(anonymized_telemetry=False))
    vector_store = VectorStore(client, "api_chunks", provider=provider)
    set_store(vector_store)
    vector_store.init()
    return vector_store
