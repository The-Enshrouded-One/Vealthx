"""
Database Session and Engine Configuration with Graceful Standalone Fallback
"""

import os
from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/ancestral_land_db"
)

try:
    engine = create_async_engine(
        DATABASE_URL,
        echo=False,
        future=True,
    )
    AsyncSessionLocal = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
except Exception:
    engine = None
    AsyncSessionLocal = None

Base = declarative_base()


async def get_db() -> AsyncGenerator[Optional[AsyncSession], None]:
    """
    Yields active database session if available; otherwise yields None for standalone operation.
    """
    if not AsyncSessionLocal:
        yield None
        return

    session = AsyncSessionLocal()
    try:
        yield session
    finally:
        try:
            await session.close()
        except BaseException:
            pass
