# BotFarm Service

Асинхронный микросервис на FastAPI для управления пулом тестовых аккаунтов (ботов). Проект реализует механизм
бронирования пользователей для выполнения E2E тестов с защитой от параллельного захвата одного и того же аккаунта.

## Технологический стек

- Python 3.11+
- FastAPI (асинхронный веб-фреймворк)
- SQLAlchemy 2.0 (ORM, асинхронный драйвер asyncpg)
- PostgreSQL (база данных)
- Alembic (управление миграциями)
- Pydantic v2 (валидация данных и настройки)
- Pytest + httpx (интеграционное и юнит-тестирование)
- Docker + Docker Compose (контейнеризация)
- Mypy (статическая проверка типов)

## Быстрый старт

### 1. Настройка окружения

Создайте файл `.env` в корневом каталоге проекта на основе следующего примера:

```env
POSTGRES_USER=botfarm_user
POSTGRES_PASSWORD=secure_password_123
POSTGRES_DB=botfarm_db
DB_HOST=postgres
DB_PORT=5432
DATABASE_URL=postgresql+asyncpg://botfarm_user:secure_password_123@postgres:5432/botfarm_db
```

### 2. Запуск приложения

Развертывание сервиса и базы данных выполняется командой:

```bash
  docker compose up --build
```

Миграции базы данных применяются автоматически при старте контейнера приложения.

### 3. Документация API

После запуска интерактивная документация доступна по адресам:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Тестирование и проверка качества

Для запуска тестов необходимо наличие запущенного контейнера с PostgreSQL.

### Запуск тестов

```bash
  pytest -v
```

### Проверка покрытия кода (Coverage)

```bash
  pytest --cov=app
```

### Статическая проверка типов (Mypy)

```bash
  mypy app
```

## Архитектура проекта

- app/api/ — маршруты FastAPI и обработка HTTP-запросов.
- app/services/ — бизнес-логика (механизмы блокировки и освобождения ботов).
- app/crud/ — прямой доступ к данным (Create, Read, Update).
- app/models/ — описание таблиц базы данных (SQLAlchemy).
- app/schemas/ — модели данных Pydantic (DTO).
- app/database.py — конфигурация подключения и управление сессиями БД.
- tests/ — иерархия тестов (api, crud, services) с использованием асинхронных фикстур.



## Примеры использования (cURL)

### Создание бота
```bash
    curl -X POST "http://localhost:8000/users/" \
         -H "Content-Type: application/json" \
         -d '{"login": "bot1@test.com", "password": "password123", "project_id": "550e8400-e29b-41d4-a716-446655440000", "env": "prod", "domain": "regular"}'
```

### Бронирование свободного бота
```bash
    curl -X POST "http://localhost:8000/users/lock" \
     -H "Content-Type: application/json" \
     -d '{"project_id": "550e8400-e29b-41d4-a716-446655440000", "env": "prod"}'
```
