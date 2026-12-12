"""Vector store (ChromaDB) wrapper: indexing, semantic search, deletion and re-indexing.

The collection records which embedding model built it. If the configured model changes, the
app refuses to run against the stale index (IndexMismatchError) instead of mixing vectors from
two different embedding spaces. `python -m scripts.reindex` rebuilds the index.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import asdict, dataclass

import chromadb
import numpy as np
from chromadb.config import Settings

from backend import config
from backend.services import embeddings
from backend.services.embeddings import EmbeddingProvider
from backend.services.retrieval import BM25Index, rrf_fuse
from backend.utils.chunking import Chunk

logger = logging.getLogger(__name__)

_FINGERPRINT_KEYS = ("embedding_provider", "embedding_model", "embedding_dim")
_EMBED_BATCH = 64


class IndexMismatchError(RuntimeError):
    """The stored vectors were produced by a different embedding model than the configured one."""


@dataclass
class IndexedDocument:
    user_id: str
    document_id: str
    filename: str
    chunks: list[Chunk]


@dataclass
class RetrievedChunk:
    id: str
    text: str
    document_id: str
    filename: str
    page: int
    chunk_index: int
    score: float  # cosine similarity to the query, 1.0 = identical direction

    def to_dict(self) -> dict:
        return asdict(self)


def _scope(user_id: str, document_id: str | None = None) -> dict:
    if document_id:
        return {"$and": [{"user_id": user_id}, {"document_id": document_id}]}
    return {"user_id": user_id}


class VectorStore:
    def __init__(self, client, collection_name: str, provider: EmbeddingProvider | None = None) -> None:
        self._client = client
        self._name = collection_name
        self._provider = provider
        self._collection = None

    @property
    def provider(self) -> EmbeddingProvider:
        return self._provider or embeddings.get_provider()

    # ------------------------------------------------------------------ lifecycle
    def _create(self, name: str):
        metadata = {"hnsw:space": "cosine", **self.provider.fingerprint()}
        return self._client.create_collection(name=name, metadata=metadata)

    def init(self):
        """Open (or create) the collection and verify it matches the configured embedding model."""
        fingerprint = self.provider.fingerprint()
        names = {getattr(item, "name", item) for item in self._client.list_collections()}
        rebuilt = f"{self._name}__rebuild"
        if self._name not in names and rebuilt in names:
            # a rebuild finished embedding but crashed before the swap: adopt its result
            logger.warning("Recovering vector index from interrupted rebuild (%s)", rebuilt)
            self._client.get_collection(rebuilt).modify(name=self._name)
            names = (names - {rebuilt}) | {self._name}
        if self._name not in names:
            self._collection = self._create(self._name)
            return self._collection

        collection = self._client.get_collection(self._name)
        stored = {key: (collection.metadata or {}).get(key) for key in _FINGERPRINT_KEYS}
        if {key: str(value) for key, value in stored.items()} != {key: str(value) for key, value in fingerprint.items()}:
            if collection.count() == 0:  # nothing to mix with: safe to start fresh
                self._client.delete_collection(self._name)
                self._collection = self._create(self._name)
                return self._collection
            raise IndexMismatchError(
                "The vector index was built with "
                f"{stored['embedding_model'] or 'an unknown (legacy) embedding'} "
                f"({stored['embedding_dim'] or '?'}-d) but the app is configured for "
                f"{fingerprint['embedding_model']} ({fingerprint['embedding_dim']}-d). "
                "Re-index your documents with `python -m scripts.reindex`, "
                "or set EMBEDDING_MODEL back to the original model."
            )
        self._collection = collection
        return collection

    @property
    def collection(self):
        if self._collection is None:
            self.init()
        return self._collection

    # ------------------------------------------------------------------ indexing
    def _add(self, collection, *, user_id: str, document_id: str, filename: str, chunks: list[Chunk]) -> None:
        for start in range(0, len(chunks), _EMBED_BATCH):
            batch = chunks[start : start + _EMBED_BATCH]
            collection.upsert(
                ids=[f"{document_id}:{start + offset}" for offset in range(len(batch))],
                documents=[chunk.text for chunk in batch],
                embeddings=self.provider.embed_documents([chunk.text for chunk in batch]),
                metadatas=[
                    {
                        "user_id": user_id,
                        "document_id": document_id,
                        "filename": filename,
                        "page": chunk.page,
                        "chunk_index": start + offset,
                    }
                    for offset, chunk in enumerate(batch)
                ],
            )

    def add_chunks(self, *, user_id: str, document_id: str, filename: str, chunks: list[Chunk]) -> None:
        if chunks:
            self._add(self.collection, user_id=user_id, document_id=document_id, filename=filename, chunks=chunks)

    def delete_document(self, user_id: str, document_id: str) -> None:
        if not document_id:  # an empty id would widen the filter to *all* of the user's documents
            raise ValueError("document_id is required")
        self.collection.delete(where=_scope(user_id, document_id))

    def count(self, user_id: str | None = None, document_id: str | None = None) -> int:
        if user_id is None:
            return self.collection.count()
        return len(self.collection.get(where=_scope(user_id, document_id), include=[])["ids"])

    # ------------------------------------------------------------------ search
    @staticmethod
    def _as_chunk(chunk_id: str, text: str, meta: dict, score: float) -> RetrievedChunk:
        return RetrievedChunk(
            id=chunk_id,
            text=text,
            document_id=meta.get("document_id", ""),
            filename=meta.get("filename", "document"),
            page=int(meta.get("page", 1)),
            chunk_index=int(meta.get("chunk_index", 0)),
            score=float(score),
        )

    def search(
        self,
        query: str,
        *,
        user_id: str,
        document_id: str | None = None,
        top_k: int | None = None,
        threshold: float | None = None,
        mode: str | None = None,
    ) -> list[RetrievedChunk]:
        """Return up to `top_k` chunks, best first, each with cosine similarity >= `threshold`."""
        top_k = top_k or config.TOP_K
        threshold = config.SIMILARITY_THRESHOLD if threshold is None else threshold
        mode = (mode or config.RETRIEVAL_MODE).lower()
        where = _scope(user_id, document_id)
        query_vector = self.provider.embed_query(query)

        if mode == "hybrid":
            ranked = self._hybrid(query, query_vector, where)
        else:
            response = self.collection.query(
                query_embeddings=[query_vector],
                n_results=max(top_k * 5, 20),
                where=where,
                include=["documents", "metadatas", "distances"],
            )
            ranked = [
                self._as_chunk(chunk_id, text, meta, 1.0 - distance)  # cosine distance -> similarity
                for chunk_id, text, meta, distance in zip(
                    response["ids"][0], response["documents"][0], response["metadatas"][0], response["distances"][0]
                )
            ]
        return [chunk for chunk in ranked if chunk.score >= threshold][:top_k]

    def _hybrid(self, query: str, query_vector: list[float], where: dict) -> list[RetrievedChunk]:
        """Exact dense scores + BM25 over the user's chunks, merged by reciprocal rank fusion.

        The corpus is one user's (<= MAX_DOCUMENTS) documents, so scoring everything exactly is cheap
        and means a keyword hit is never lost just because it fell outside an ANN candidate pool.
        """
        data = self.collection.get(where=where, include=["documents", "metadatas", "embeddings"])
        ids = list(data["ids"])
        if not ids:
            return []
        matrix = np.asarray(data["embeddings"], dtype=np.float32)
        similarities = matrix @ np.asarray(query_vector, dtype=np.float32)
        dense_order = [ids[i] for i in np.argsort(-similarities)]
        bm25_order = [ids[i] for i in BM25Index(data["documents"]).ranked(query)]
        by_id = {
            chunk_id: self._as_chunk(chunk_id, text, meta, similarities[i])
            for i, (chunk_id, text, meta) in enumerate(zip(ids, data["documents"], data["metadatas"]))
        }
        return [by_id[chunk_id] for chunk_id in rrf_fuse([dense_order, bm25_order], k=config.RRF_K)]

    # ------------------------------------------------------------------ maintenance
    def export_documents(self) -> dict[str, IndexedDocument]:
        """Chunk text currently stored, grouped by document. Works on legacy collections too
        (no model check), which is what makes re-indexing possible after a model change."""
        if self._name not in {getattr(item, "name", item) for item in self._client.list_collections()}:
            return {}
        data = self._client.get_collection(self._name).get(include=["documents", "metadatas"])
        grouped: dict[str, list[tuple[int, Chunk]]] = {}
        documents: dict[str, IndexedDocument] = {}
        for text, meta in zip(data["documents"], data["metadatas"]):
            document_id = meta["document_id"]
            documents.setdefault(
                document_id,
                IndexedDocument(meta["user_id"], document_id, meta.get("filename", "document"), []),
            )
            grouped.setdefault(document_id, []).append(
                (int(meta.get("chunk_index", 0)), Chunk(text=text, page=int(meta.get("page", 1))))
            )
        for document_id, items in grouped.items():
            documents[document_id].chunks = [chunk for _, chunk in sorted(items, key=lambda item: item[0])]
        return documents

    def rebuild(self, documents: list[IndexedDocument], progress=None) -> int:
        """Replace the whole index with `documents`, embedded by the configured model.

        Built under a temporary name and swapped in only when complete, so a failure midway
        leaves the old index untouched. Returns the number of chunks indexed.
        """
        temp_name = f"{self._name}__rebuild"
        if temp_name in {getattr(item, "name", item) for item in self._client.list_collections()}:
            self._client.delete_collection(temp_name)
        temp = self._create(temp_name)
        total = 0
        for document in documents:
            self._add(
                temp,
                user_id=document.user_id,
                document_id=document.document_id,
                filename=document.filename,
                chunks=document.chunks,
            )
            total += len(document.chunks)
            if progress:
                progress(document, total)
        if self._name in {getattr(item, "name", item) for item in self._client.list_collections()}:
            self._client.delete_collection(self._name)
        temp.modify(name=self._name)
        self._collection = self._client.get_collection(self._name)
        return total


# ---------------------------------------------------------------------- process-wide store
_store: VectorStore | None = None


def get_store() -> VectorStore:
    global _store
    if _store is None:
        client = chromadb.PersistentClient(
            path=str(config.VECTOR_DB_DIR),
            settings=Settings(anonymized_telemetry=False),
        )
        _store = VectorStore(client, config.VECTOR_COLLECTION_NAME)
    return _store


def set_store(store: VectorStore | None) -> None:
    global _store
    _store = store


def init_vector_store() -> None:
    get_store().init()


# Chroma and the embedding model are synchronous and CPU-bound: run them off the event loop.
async def add_document_chunks(*, user_id: str, document_id: str, filename: str, chunks: list[Chunk]) -> None:
    await asyncio.to_thread(
        get_store().add_chunks, user_id=user_id, document_id=document_id, filename=filename, chunks=chunks
    )


async def retrieve_relevant_chunks(
    query: str,
    *,
    user_id: str,
    document_id: str | None = None,
    top_k: int | None = None,
    threshold: float | None = None,
) -> list[RetrievedChunk]:
    return await asyncio.to_thread(
        get_store().search, query, user_id=user_id, document_id=document_id, top_k=top_k, threshold=threshold
    )


async def delete_document_chunks(user_id: str, document_id: str) -> None:
    await asyncio.to_thread(get_store().delete_document, user_id, document_id)
