import asyncio

import pytest
from sqlalchemy import NullPool
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from httpx import AsyncClient, ASGITransport

from app.database import Base
from app.dependencies import get_db
from app.main import app

TEST_DATABASE_URL = "postgresql+asyncpg://botfarm_user:secure_password_123@127.0.0.1:5432/test_db"


@pytest.fixture(scope="session")
def event_loop():
    """
    Создает единый цикл событий (event loop) для всей тестовой сессии.
    Это необходимо для корректной работы асинхронных драйверов БД.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def db_engine():
    """
    Инициализирует движок тестовой БД.
    Создает все таблицы перед началом тестов и удаляет их после завершения.
    """
    engine = create_async_engine(TEST_DATABASE_URL,poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()

@pytest.fixture
async def db_session(db_engine):
    """
    Создает изолированную сессию базы данных для каждого теста.
    Все изменения откатываются (rollback) после завершения теста.
    """
    Session = async_sessionmaker(db_engine, expire_on_commit=False)
    async with Session() as session:
        yield session
        await session.rollback()

@pytest.fixture
async def client(db_session):
    """
    Виртуальный клиент для выполнения HTTP-запросов к API.
    Подменяет реальную сессию БД (get_db) на тестовую.
    """

    async def _get_test_db():
        yield db_session

    app.dependency_overrides[get_db] = _get_test_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.fixture
def user_data_factory():
    """
    Фабрика для создания словарей с данными пользователей.
    Позволяет генерировать разных юзеров в одном тесте.
    """

    def _make_user_data(num: int = 1, project_id: str = "550e8400", env: str = "prod", domain: str = "regular"):
        return {
            "login": f"bot_{num}@test.com",
            "password": "secure_password_123",
            "project_id": f"{project_id}-e29b-41d4-a716-446655440000",
            "env": env,
            "domain": domain
        }

    return _make_user_data


@pytest.fixture
def lock_request_data(valid_user_data):
    """
    Возвращает данные для запроса блокировки бота.
    Берет project_id и env из основной фикстуры данных пользователя.
    """
    return {
        "project_id": valid_user_data["project_id"],
        "env": valid_user_data["env"]
    }
