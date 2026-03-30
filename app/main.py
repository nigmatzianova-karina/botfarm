from fastapi import FastAPI

from app.config import settings
from app.database import db_manager

from app.api.users import router as users_router


async def lifespan(app: FastAPI):
    """
    Управление жизненным циклом приложения.
    Выполняется при запуске и остановке.
    """
    print("=" * 50)
    print("Запуск BotFarm сервиса")
    print(f"Окружение: {settings.app_env}")
    print(f"Debug режим: {settings.debug}")
    print("Подключение к БД...")
    await db_manager.initialize()
    print("Подключение к БД установлено")
    print("=" * 50)

    yield

    print("Закрытие соединения с БД...")
    await db_manager.close()
    print("Соединение закрыто")


app = FastAPI(
    title="BotFarm API",
    description="Сервис для управления тестовыми пользователями (ботоферма)",
    version="1.0.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
)

app.include_router(users_router)


@app.get("/")
async def root():
    """Корневой эндпоинт - информация о сервисе"""
    return {
        "service": "BotFarm",
        "version": "1.0.0",
        "status": "running",
        "environment": settings.app_env
    }


@app.get("/health")
async def health_check():
    """
    Проверка работоспособности.
    Используется Kubernetes для проверки, жив ли контейнер.
    """
    return {"status": "alive"}


@app.get("/ready")
async def readiness_check():
    """
    Проверка готовности (readiness probe).
    Проверяет, что приложение готово принимать трафик и БД подключена.
    """
    try:
        from sqlalchemy import text

        async for session in db_manager.get_session():
            await session.execute(text("SELECT 1"))
            break

        return {
            "status": "ready",
            "database": "connected",
            "environment": settings.app_env
        }
    except Exception as e:
        return {
            "status": "not ready",
            "database": "error",
            "error": str(e)
        }


@app.get("/info")
async def service_info():
    """Детальная информация о сервисе"""
    return {
        "name": "BotFarm Microservice",
        "description": "Сервис для E2E тестирования",
        "version": "1.0.0",
        "features": [
            "create_user - создание пользователя",
            "get_users - список пользователей",
            "lock_user - блокировка пользователя",
            "free_users - снятие блокировок"
        ],
        "config": {
            "environment": settings.app_env,
            "debug": settings.debug,
            "database": settings.postgres_db,
            "lock_timeout": settings.lock_timeout_seconds
        }
    }
