import pytest
from pydantic import ValidationError

from app.crud import create_user, get_users
from app.schemas import UserCreate


@pytest.mark.asyncio
async def test_create_user_db(db_session, user_data_factory):
    raw_data = user_data_factory(num=30)
    user_schema = UserCreate(**raw_data)

    user = await create_user(session=db_session, user_in=user_schema)

    assert user.id is not None


@pytest.mark.asyncio
async def test_create_user_invalid_data_schema(db_session):
    raw_data = {
        "login": f"bot_num1",
        "password": "secure_password_123",
        "project_id": f"345e8744-e29b-41d4-a716-446655440000",
        "env": "prod",
        "domain": "regular"
    }

    with pytest.raises(ValidationError):
        UserCreate(**raw_data)


@pytest.mark.asyncio
async def test_get_users_empty_db(db_session):
    result = await get_users(session=db_session)

    assert result == []


@pytest.mark.asyncio
async def test_get_users_with_data_db(db_session, user_data_factory):
    raw_data = user_data_factory(num=12)
    user_schema = UserCreate(**raw_data)
    user = await create_user(session=db_session, user_in=user_schema)

    result = await get_users(session=db_session)
    print(result)

    assert result[0].id == user.id
    assert len(result) == 1
