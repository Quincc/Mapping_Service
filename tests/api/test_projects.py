import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.session import get_db
from app.main import create_app


@pytest.fixture
def client(tmp_path):
    test_engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    test_sessions = async_sessionmaker(test_engine, expire_on_commit=False)

    async def prepare_database():
        async with test_engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def override_get_db():
        async with test_sessions() as session:
            yield session

    asyncio.run(prepare_database())
    app = create_app(initialize_database=False)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    asyncio.run(test_engine.dispose())


def create_project(client: TestClient, name: str) -> dict:
    response = client.post("/projects/", json={"name": name})
    assert response.status_code == 201
    return response.json()


def test_ping(client):
    response = client.get("/ping")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_project(client):
    response = client.post("/projects/", json={"name": "  Demo  "})

    assert response.status_code == 201
    assert response.json()["name"] == "Demo"

    read_response = client.get(f"/projects/{response.json()['id']}")
    assert "api_key" not in read_response.json()


def test_duplicate_project_name_returns_conflict(client):
    create_project(client, "Demo")

    response = client.post("/projects/", json={"name": "Demo"})

    assert response.status_code == 409
    assert response.json()["detail"] == "project_name_already_exists"


def test_project_cannot_delete_another_project(client):
    owner = create_project(client, "Owner")
    target = create_project(client, "Target")

    response = client.delete(
        f"/projects/{target['id']}",
        headers={"X-PROJECT-ID": owner["id"], "X-API-KEY": owner["api_key"]},
    )

    assert response.status_code == 403
    assert client.get(f"/projects/{target['id']}").status_code == 200
