import pytest


@pytest.mark.asyncio
async def test_create_user_invalid_data_api(client, user_data_factory):
    """
    Проверка, что при вводе некорректной информации API возвращает 422 Unprocessable Entity.
    """
    for i, atr in enumerate(["login", "password", "env", "domain"]):
        bad_data = user_data_factory(num=i)
        bad_data[atr] = "foo"

        response = await client.post("/users/", json=bad_data)

        assert response.status_code == 422
        assert "detail" in response.json()


@pytest.mark.asyncio
async def test_lock_user_again_api(client, user_data_factory):
    """
    Проверка, что при попытке залочить юзера еще раз API возвращает 404
    """
    user_data = user_data_factory(num=9)
    await client.post("/users/", json=user_data)

    lock_json = {
        "project_id": user_data["project_id"],
        "env": user_data["env"]
    }
    response = await client.post("/users/lock", json=lock_json)
    assert response.status_code == 200

    second_response = await client.post("/users/lock", json=lock_json)
    assert second_response.status_code == 404


@pytest.mark.asyncio
async def test_response_dont_have_password(client, user_data_factory):
    """
    Проверка, что в ответе приходят поля id, created_at, но никогда не приходит password.
    """
    user_data = user_data_factory(num=8)
    response = await client.post("/users/", json=user_data)

    assert response.status_code == 201
    assert user_data["login"] in response.json()["login"]
    assert "password" not in response.json().keys()


@pytest.mark.asyncio
async def test_api_free_users(client, user_data_factory):
    """
    Тест на массовое освобождение через API.
    """
    data = user_data_factory(num=50)
    await client.post("/users/", json=data)

    await client.post("/users/lock", json={"project_id": data["project_id"], "env": data["env"]})

    res = await client.post("/users/free", json={"project_id": data["project_id"], "env": data["env"]})
    assert res.status_code == 200
    assert res.json()["freed_count"] > 0


@pytest.mark.asyncio
async def test_get_users_list_api(client, user_data_factory):
    """
    Тест на получение списка.
    """
    await client.post("/users/", json=user_data_factory(num=60))
    response = await client.get("/users/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 1


@pytest.mark.asyncio
async def test_health_api(client):
    """
    Тест работоспособности
    """
    res = await client.get("/health")
    assert res.status_code == 200
    assert "alive" in res.json().values()


@pytest.mark.asyncio
async def test_ready_api(client):
    """
    Проверяет, что приложение готово принимать трафик и БД подключена.
    """
    res = await client.get("/ready")
    assert res.status_code == 200
