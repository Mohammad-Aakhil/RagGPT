from chromadb import PersistentClient

from backend.config import VECTOR_COLLECTION_NAME, VECTOR_DB_DIR
from backend.services.embedding_service import get_embedding

_client = PersistentClient(path=str(VECTOR_DB_DIR))
_collection = None


def init_vector_store() -> None:
    global _collection
    if _collection is None:
        _collection = _client.get_or_create_collection(
            name=VECTOR_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )


def _get_collection():
    if _collection is None:
        init_vector_store()
    return _collection


def _build_where(user_id: str, document_id: str | None = None) -> dict:
    if document_id:
        return {"$and": [{"user_id": user_id}, {"document_id": document_id}]}
    return {"user_id": user_id}


async def add_document_chunks(
    *,
    user_id: str,
    document_id: str,
    chunks: list[str],
    embeddings: list[list[float]],
) -> None:
    if not chunks:
        return
    collection = _get_collection()
    ids = [f"{document_id}:{index}" for index in range(len(chunks))]
    metadatas = [
        {
            "user_id": user_id,
            "document_id": document_id,
            "chunk_index": index,
        }
        for index in range(len(chunks))
    ]
    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )


async def retrieve_relevant_chunks(
    query: str,
    *,
    user_id: str,
    top_k: int = 3,
    document_id: str | None = None,
) -> list[str]:
    collection = _get_collection()
    query_embedding = await get_embedding(query)
    response = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=_build_where(user_id, document_id),
        include=["documents"],
    )
    documents = response.get("documents", [])
    if not documents:
        return []
    return documents[0]


async def delete_document_chunks(user_id: str, document_id: str) -> None:
    collection = _get_collection()
    collection.delete(where={"$and": [{"user_id": user_id}, {"document_id": document_id}]})
