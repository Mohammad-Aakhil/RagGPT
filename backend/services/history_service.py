"""Per-user chat history stored in SQLite."""

from __future__ import annotations

import json
import uuid
from typing import Any

from sqlalchemy import delete, select

from backend.config import CHAT_HISTORY_LIMIT
from backend.db.entities import ChatMessage
from backend.db.session import AsyncSessionLocal
from backend.utils.timeutils import iso_utc


async def save_exchange(
    *,
    user_id: str,
    document_id: str | None,
    question: str,
    answer: str,
    sources: list[dict[str, Any]],
) -> None:
    async with AsyncSessionLocal() as session:
        session.add_all(
            [
                ChatMessage(id=str(uuid.uuid4()), user_id=user_id, document_id=document_id, role="user", content=question),
                ChatMessage(
                    id=str(uuid.uuid4()),
                    user_id=user_id,
                    document_id=document_id,
                    role="assistant",
                    content=answer,
                    sources_json=json.dumps(sources),
                ),
            ]
        )
        await session.commit()


async def list_history(user_id: str, limit: int = CHAT_HISTORY_LIMIT) -> list[dict[str, Any]]:
    """Most recent `limit` messages for the user, returned oldest first."""
    async with AsyncSessionLocal() as session:
        statement = (
            select(ChatMessage)
            .where(ChatMessage.user_id == user_id)
            .order_by(ChatMessage.created_at.desc(), ChatMessage.role.asc())
            .limit(limit)
        )
        rows = list((await session.execute(statement)).scalars().all())
    rows.reverse()
    return [
        {
            "id": row.id,
            "role": row.role,
            "content": row.content,
            "document_id": row.document_id,
            "sources": json.loads(row.sources_json) if row.sources_json else [],
            "created_at": iso_utc(row.created_at),
        }
        for row in rows
    ]


async def clear_history(user_id: str) -> int:
    async with AsyncSessionLocal() as session:
        result = await session.execute(delete(ChatMessage).where(ChatMessage.user_id == user_id))
        await session.commit()
        return result.rowcount or 0
