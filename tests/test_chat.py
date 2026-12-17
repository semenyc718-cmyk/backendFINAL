
import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.models import Base
from app.api.deps import get_session
from app.main import app


# Фикстура для создания временной базы данных
@pytest.fixture
def client(tmp_path):
    engine = create_async_engine(
        f"sqlite+aiosqlite:///{tmp_path / 'test.db'}"
    )

    TestSessionLocal = async_sessionmaker(
        bind=engine,
        expire_on_commit=False
    )

    async def setup():
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    asyncio.run(setup())

    async def override_get_session():
        async with TestSessionLocal() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        asyncio.run(engine.dispose())


# Регистрация и авторизация тестового пользователя
def login(client, username="reader"):
    response = client.post(
        "/auth/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "username": username,
            "password": "password123"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


# Проверка создания чат-сессии
def test_create_session(client):
    headers = login(client)

    response = client.post(
        "/chat/session",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] > 0


# Проверка отправки и сохранения сообщений
def test_send_message(client):
    headers = login(client)

    response = client.post(
        "/chat/session",
        headers=headers
    )

    session_id = response.json()["id"]

    response = client.post(
        "/chat/message",
        headers=headers,
        json={
            "session_id": session_id,
            "content": "доставка"
        }
    )

    assert response.status_code == 200

    bot_message = response.json()

    response = client.get(
        f"/chat/history/{session_id}",
        headers=headers
    )

    assert response.status_code == 200

    messages = response.json()["messages"]

    assert len(messages) == 2
    assert messages[0]["sender"] == "user"
    assert messages[0]["content"] == "доставка"
    assert messages[1]["sender"] == "bot"
    assert messages[1]["content"] == bot_message["content"]


# Проверка истории и ограничения доступа
def test_get_history(client):
    headers = login(client)

    response = client.post(
        "/chat/session",
        headers=headers
    )

    session_id = response.json()["id"]

    response = client.get(
        f"/chat/history/{session_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["messages"] == []

    other_headers = login(client, "other")

    response = client.get(
        f"/chat/history/{session_id}",
        headers=other_headers
    )

    assert response.status_code == 404

    response = client.post(
        "/chat/message",
        headers=other_headers,
        json={
            "session_id": session_id,
            "content": "Привет"
        }
    )

    assert response.status_code == 404

    response = client.post(
        "/chat/message",
        headers=headers,
        json={
            "session_id": session_id,
            "content": "   "
        }
    )

    assert response.status_code == 422
