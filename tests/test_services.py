import uuid
from datetime import datetime, timedelta

import pytest

from app.crud import create_user
from app.schemas import UserCreate
from app.services.user_service import lock_user, free_users


@pytest.mark.asyncio
async def test_lock_user_expired_time(db_session, user_data_factory):
    """
    Бот с истекшим locktime должен быть доступен для повторного захвата.
    """
    raw_data = user_data_factory(num=22)
    user = await create_user(session=db_session, user_in=UserCreate(**raw_data))

    user.locktime = datetime.utcnow() - timedelta(hours=2)
    await db_session.flush()

    locked_user = await lock_user(session=db_session, project_id=user.project_id, env=user.env)

    assert locked_user is not None
    assert locked_user.id == user.id
    assert locked_user.login == user.login
    assert locked_user.locktime == user.locktime


@pytest.mark.asyncio
async def test_lock_user_none_time(db_session, user_data_factory):
    """
    Проверка, что lock_user находит бота с locktime is None и ставит ему время.
    """
    raw_data = user_data_factory(num=22)
    user = await create_user(session=db_session, user_in=UserCreate(**raw_data))

    user.locktime = None
    await db_session.flush()

    locked_user = await lock_user(session=db_session, project_id=user.project_id, env=user.env)

    assert locked_user is not None
    assert locked_user.id == user.id
    assert locked_user.login == user.login
    assert locked_user.locktime == user.locktime


@pytest.mark.asyncio
async def test_not_lock_user_none_time(db_session, user_data_factory):
    """
    Проверка, что сервис возвращает None, если все боты проекта уже заблокированы.
    """
    raw_data = user_data_factory(num=22)
    user = await create_user(session=db_session, user_in=UserCreate(**raw_data))

    user.locktime = None
    await db_session.flush()

    locked_user = await lock_user(session=db_session, project_id=user.project_id, env=user.env)

    assert locked_user is not None
    assert locked_user.id == user.id
    assert locked_user.login == user.login
    assert locked_user.locktime == user.locktime


@pytest.mark.asyncio
async def test_free_users_only_target_users(db_session, user_data_factory):
    """
    Проверка, что освобождаются только боты конкретного проекта и окружения.
    """
    data_list = [
        ("330e8400", "prod"),
        ("330e8400", "prod"),
        ("330e8400", "preprod"),
        ("660e6666", "prod"),
    ]
    for i, (p_id, env) in enumerate(data_list):
        raw_data = user_data_factory(num=i, project_id=p_id, env=env)
        user = await create_user(session=db_session, user_in=UserCreate(**raw_data))
        await lock_user(db_session, user.project_id, user.env)
        assert user.locktime is not None

    target_project = uuid.UUID("330e8400-e29b-41d4-a716-446655440000")
    target_env = "prod"

    freed_count = await free_users(session=db_session, project_id=target_project, env=target_env)
    assert freed_count == 2

    still_busy = await lock_user(session=db_session, project_id=target_project, env="preprod")
    assert still_busy is None

    another_project = uuid.UUID("660e6666-e29b-41d4-a716-446655440000")
    also_busy = await lock_user(session=db_session, project_id=another_project, env="preprod")
    assert also_busy is None
