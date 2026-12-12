from typing import Any
from sqlalchemy import desc, func, select

from backend.db.entities import Document, DocumentChunk
from backend.db.session import AsyncSessionLocal


async def count_documents_for_user(user_id: str) -> int:
    async with AsyncSessionLocal() as session:
        statement = select(func.count(Document.id)).where(Document.user_id == user_id)
        value = await session.scalar(statement)
        return int(value or 0)


async def save_document_and_chunks(
    *,
    document_id: str,
    user_id: str,
    filename: str,
    stored_path: str,
    file_size_bytes: int,
    page_count: int,
    chunks: list[str],
) -> None:
    async with AsyncSessionLocal() as session:
        document = Document(
            id=document_id,
            user_id=user_id,
            filename=filename,
            stored_path=stored_path,
            file_size_bytes=file_size_bytes,
            page_count=page_count,
            chunk_count=len(chunks),
        )
        session.add(document)

        chunk_rows = [
            DocumentChunk(
                id=f"{document_id}:{index}",
                document_id=document_id,
                user_id=user_id,
                chunk_index=index,
                char_count=len(chunk),
            )
            for index, chunk in enumerate(chunks)
        ]
        session.add_all(chunk_rows)
        await session.commit()


async def delete_document_and_chunks(document_id: str, user_id: str) -> None:
    async with AsyncSessionLocal() as session:
        statement = select(Document).where(Document.id == document_id, Document.user_id == user_id)
        document = await session.scalar(statement)
        if document:
            await session.delete(document)
            await session.commit()


async def document_exists_for_user(document_id: str, user_id: str) -> bool:
    async with AsyncSessionLocal() as session:
        statement = select(Document.id).where(Document.id == document_id, Document.user_id == user_id)
        value = await session.scalar(statement)
        return value is not None


async def list_recent_documents(user_id: str, limit: int = 50) -> list[dict[str, Any]]:
    async with AsyncSessionLocal() as session:
        statement = (
            select(Document)
            .where(Document.user_id == user_id)
            .order_by(desc(Document.created_at))
            .limit(limit)
        )
        result = await session.execute(statement)
        documents = result.scalars().all()
        return [
            {
                "id": item.id,
                "filename": item.filename,
                "file_size_bytes": item.file_size_bytes,
                "page_count": item.page_count,
                "chunk_count": item.chunk_count,
                "created_at": item.created_at.isoformat(),
            }
            for item in documents
        ]
