import pytest

from backend.services.rag_service import IndexedDocument, IndexMismatchError, VectorStore
from backend.services.retrieval import BM25Index, rrf_fuse, tokenize
from backend.utils.chunking import Chunk
from tests.conftest import ConceptProvider

HANDBOOK = [
    Chunk("Employees receive 25 days of paid annual leave each year.", 1),
    Chunk("A lost laptop must be reported to the IT desk within 24 hours.", 2),
    Chunk("The cafeteria serves lunch from noon until two.", 3),
]


def add_handbook(store, user="alice", document_id="doc-1"):
    store.add_chunks(user_id=user, document_id=document_id, filename="handbook.pdf", chunks=HANDBOOK)


# ---------------------------------------------------------------- pure helpers
def test_tokenize_drops_stopwords_and_punctuation():
    assert tokenize("What is the Notice-Period?") == ["notice", "period"]


def test_bm25_ranks_matching_document_first_and_skips_non_matches():
    index = BM25Index(["cats purr loudly", "dogs bark", "cats and dogs"])
    assert index.ranked("cats purr") == [0, 2]
    assert index.ranked("giraffe") == []


def test_rrf_rewards_items_ranked_well_by_both_lists():
    assert rrf_fuse([["a", "b", "c"], ["b", "c", "a"]])[0] == "b"


# ---------------------------------------------------------------- ingestion + ranking
def test_ingestion_stores_chunks_with_citation_metadata(store):
    add_handbook(store)
    assert store.count("alice") == 3
    results = store.search("cafeteria lunch", user_id="alice", threshold=0)
    assert results[0].filename == "handbook.pdf"
    assert results[0].page == 3
    assert results[0].chunk_index == 2


def test_paraphrased_question_ranks_the_right_chunk_first(store):
    add_handbook(store)
    results = store.search("How many vacation days do I get?", user_id="alice", threshold=0)
    assert results[0].text.startswith("Employees receive 25 days")
    assert results[0].score > results[-1].score


def test_scores_are_sorted_and_capped_by_top_k(store):
    add_handbook(store)
    results = store.search("laptop leave lunch", user_id="alice", top_k=2, threshold=0)
    assert len(results) == 2
    assert results[0].score >= results[1].score


def test_threshold_filters_irrelevant_chunks(store):
    add_handbook(store)
    assert store.search("Who won the football world cup?", user_id="alice", threshold=0.3) == []


def test_search_is_isolated_per_user_and_per_document(store):
    add_handbook(store, user="alice", document_id="doc-1")
    add_handbook(store, user="bob", document_id="doc-2")
    assert {c.document_id for c in store.search("laptop", user_id="alice", threshold=0)} == {"doc-1"}
    assert store.search("laptop", user_id="carol", threshold=0) == []
    assert store.search("laptop", user_id="alice", document_id="doc-2", threshold=0) == []


def test_hybrid_mode_returns_scored_chunks(store):
    add_handbook(store)
    results = store.search("lost laptop IT desk", user_id="alice", threshold=0, mode="hybrid")
    assert results[0].text.startswith("A lost laptop")


def test_delete_removes_only_that_documents_vectors(store):
    add_handbook(store, document_id="doc-1")
    add_handbook(store, document_id="doc-2")
    store.delete_document("alice", "doc-1")
    assert store.count("alice", "doc-1") == 0
    assert store.count("alice", "doc-2") == 3


# ---------------------------------------------------------------- model mismatch guard
def test_changing_embedding_model_is_refused(chroma_client, store):
    add_handbook(store)
    other_model = VectorStore(chroma_client, "test_chunks", provider=ConceptProvider(model="concept-v2"))
    with pytest.raises(IndexMismatchError, match="concept-v1.*concept-v2|scripts.reindex"):
        other_model.init()


def test_legacy_index_without_model_metadata_is_refused(chroma_client):
    legacy = chroma_client.create_collection("legacy_chunks", metadata={"hnsw:space": "cosine"})
    legacy.add(ids=["d:0"], documents=["old"], embeddings=[[1.0] + [0.0] * 511],
               metadatas=[{"user_id": "u", "document_id": "d", "chunk_index": 0}])
    with pytest.raises(IndexMismatchError, match="legacy"):
        VectorStore(chroma_client, "legacy_chunks", provider=ConceptProvider()).init()


def test_empty_mismatched_index_is_recreated_silently(chroma_client):
    chroma_client.create_collection("empty_chunks", metadata={"hnsw:space": "cosine"})
    store = VectorStore(chroma_client, "empty_chunks", provider=ConceptProvider())
    store.init()
    assert store.collection.metadata["embedding_model"] == "concept-v1"


def test_rebuild_reembeds_everything_with_the_new_model(chroma_client, store):
    add_handbook(store)
    exported = store.export_documents()
    assert exported["doc-1"].chunks == HANDBOOK  # text, page and order survive export

    new_store = VectorStore(chroma_client, "test_chunks", provider=ConceptProvider(model="concept-v2"))
    assert new_store.rebuild([IndexedDocument("alice", "doc-1", "handbook.pdf", exported["doc-1"].chunks)]) == 3
    new_store.init()  # no longer raises
    assert new_store.collection.metadata["embedding_model"] == "concept-v2"
    assert new_store.search("vacation", user_id="alice", threshold=0)[0].page == 1


def test_delete_with_empty_document_id_is_refused(store):
    add_handbook(store)
    with pytest.raises(ValueError):
        store.delete_document("alice", "")
    assert store.count("alice") == 3


def test_interrupted_rebuild_is_recovered_on_startup(chroma_client, provider):
    """Crash after the old index was deleted but before the rebuilt one was renamed."""
    temp = chroma_client.create_collection(
        "test_chunks__rebuild", metadata={"hnsw:space": "cosine", **provider.fingerprint()}
    )
    store = VectorStore(chroma_client, "test_chunks", provider=provider)
    store._add(temp, user_id="alice", document_id="doc-1", filename="handbook.pdf", chunks=HANDBOOK)
    store.init()
    assert store.count("alice") == 3
