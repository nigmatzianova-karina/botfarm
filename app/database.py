from typing import Optional, AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine, AsyncSession
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

class Base(DeclarativeBase):
    pass

class DatabaseManager:
    """Менеджер для управления подключениями к БД"""
    def __init__(self, database_url: str):
        self._database_url = database_url
        self._engine: Optional[AsyncEngine] = None
        self._async_session_maker: Optional[async_sessionmaker] = None

    async def initialize(self) -> None:
        if self._engine is not None:
            return

        self._engine = create_async_engine(
            self._database_url,
            echo=settings.debug,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            pool_recycle=3600,
        )

        self._async_session_maker = async_sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )

    async def close(self) -> None:
        if self._engine is None:
            return

        await self._engine.dispose()
        self._engine = None
        self._async_session_maker = None

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Dependency Injection: получить сессию БД.
        Использование:
            async for session in get_db():
                # работа с session
        """
        if self._async_session_maker is None:
            await self.initialize()

        async with self._async_session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    @property
    def engine(self) -> AsyncEngine:
        """Получить engine"""
        if self._engine is None:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        return self._engine

db_manager = DatabaseManager(settings.database_url)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency для FastAPI"""
    async for session in db_manager.get_session():
        yield session
