"""Rebuild the vector index with the currently configured embedding model.

Run from the repository root after changing EMBEDDING_MODEL (or once, to migrate an index built
by the old hash embedding):

    python -m scripts.reindex            # re-ingest every document
    python -m scripts.reindex --dry-run  # only report what would happen

Each document is re-read from its original upload (so it also gets the current chunking and page
numbers). If an original file is missing, the chunk text already stored in the index is
re-embedded instead. SQLite chunk metadata is updated to match.

Stop the API server first: the rebuild swaps the Chroma collection underneath it, and uploads made
during a rebuild would not be included.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from sqlalchemy import delete, select

from backend import config
from backend.db.entities import Document, DocumentChunk
from backend.db.session import AsyncSessionLocal, init_database
from backend.services.file_service import UnsupportedFileError, extract_pages
from backend.services.rag_service import IndexedDocument, get_store
from backend.utils.chunking import chunk_pages


async def _load_documents() -> list[Document]:
    async with AsyncSessionLocal() as session:
        return list((await session.execute(select(Document))).scalars().all())


async def _update_chunk_rows(document: IndexedDocument) -> None:
    async with AsyncSessionLocal() as session:
        await session.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document.document_id))
        session.add_all(
            DocumentChunk(
                id=f"{document.document_id}:{index}",
                document_id=document.document_id,
                user_id=document.user_id,
                chunk_index=index,
                char_count=len(chunk.text),
            )
            for index, chunk in enumerate(document.chunks)
        )
        row = await session.get(Document, document.document_id)
        if row is not None:
            row.chunk_count = len(document.chunks)
        await session.commit()


async def main(dry_run: bool) -> int:
    await init_database()
    store = get_store()
    stored = store.export_documents()
    rows = await _load_documents()
    print("Make sure the API server is stopped before re-indexing.")
    print(f"Embedding model: {config.EMBEDDING_PROVIDER}/{config.EMBEDDING_MODEL}")
    print(f"Documents in SQLite: {len(rows)} | documents in vector index: {len(stored)}")

    plan: list[IndexedDocument] = []
    for row in rows:
        source = "file"
        try:
            pages, _ = extract_pages(row.filename, Path(row.stored_path).read_bytes())
            chunks = chunk_pages(pages, chunk_size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP)
        except (OSError, UnsupportedFileError) as error:
            if row.id not in stored:
                print(f"  SKIP {row.filename}: original unreadable ({error}) and no stored chunks")
                continue
            source, chunks = "stored chunks", stored[row.id].chunks
        plan.append(IndexedDocument(row.user_id, row.id, row.filename, chunks))
        print(f"  {row.filename}: {len(chunks)} chunks (from {source})")

    orphans = set(stored) - {row.id for row in rows}
    if orphans:
        print(f"  Dropping {len(orphans)} vector-only document(s) with no SQLite record")

    if dry_run:
        print("Dry run: nothing changed.")
        return 0

    total = store.rebuild(plan, progress=lambda doc, n: print(f"  indexed {doc.filename} (total {n} chunks)"))
    for document in plan:
        await _update_chunk_rows(document)
    print(f"Done: {total} chunks re-embedded with {config.EMBEDDING_MODEL}.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="report the plan without changing anything")
    sys.exit(asyncio.run(main(parser.parse_args().dry_run)))
