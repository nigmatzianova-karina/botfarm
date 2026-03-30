from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import db_manager


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency для FastAPI"""
    async for session in db_manager.get_session():
        yield session
