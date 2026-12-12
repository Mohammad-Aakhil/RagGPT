from __future__ import annotations

from pathlib import Path

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection


MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"


async def run_sql_migrations(connection: AsyncConnection) -> None:
    await connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                applied_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    )

    result = await connection.execute(text("SELECT version FROM schema_migrations"))
    applied_versions = {row[0] for row in result.fetchall()}

    for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
        if path.name in applied_versions:
            continue

        sql_text = path.read_text(encoding="utf-8")
        statements = [statement.strip() for statement in sql_text.split(";") if statement.strip()]
        for statement in statements:
            await connection.execute(text(statement))

        await connection.execute(
            text("INSERT INTO schema_migrations (version) VALUES (:version)"),
            {"version": path.name},
        )
