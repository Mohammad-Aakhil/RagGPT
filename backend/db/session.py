from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from backend.config import SQLITE_DATABASE_URL
from backend.db.base import Base
from backend.db.migrations import run_sql_migrations

engine = create_async_engine(SQLITE_DATABASE_URL, future=True)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_database() -> None:
    async with engine.begin() as connection:
        await run_sql_migrations(connection)
        await connection.run_sync(Base.metadata.create_all)
