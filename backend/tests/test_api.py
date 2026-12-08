
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db


@pytest.fixture
def client(tmp_path):
    # Создаём отдельную временную базу для тестов
    test_database = tmp_path / "test_webmonitor.db"

    test_engine = create_engine(
        f"sqlite:///{test_database.as_posix()}",
        connect_args={"check_same_thread": False}
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    # Создаём таблицы в тестовой базе
    Base.metadata.create_all(bind=test_engine)

    # Подменяем подключение к основной базе
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    test_client = TestClient(app)

    yield test_client

    # Удаляем временные настройки и базу
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


# 1. Проверка получения списка сайтов
def test_get_sites(client):
    response = client.get("/sites")

    assert response.status_code == 200
    assert response.json() == []


# 2. Проверка добавления сайта
def test_create_site(client):
    response = client.post(
        "/sites",
        json={
            "name": "Google",
            "url": "https://www.google.com"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Google"
    assert response.json()["url"] == "https://www.google.com"


# 3. Проверка удаления сайта
def test_delete_site(client):
    create_response = client.post(
        "/sites",
        json={
            "name": "Google",
            "url": "https://www.google.com"
        }
    )

    site_id = create_response.json()["id"]

    delete_response = client.delete(f"/sites/{site_id}")

    assert delete_response.status_code == 200

    list_response = client.get("/sites")
    assert list_response.json() == []


# 4. Проверка запрета дублирования сайтов
def test_create_duplicate_site(client):
    site = {
        "name": "Google",
        "url": "https://www.google.com"
    }

    first_response = client.post("/sites", json=site)
    second_response = client.post("/sites", json=site)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


# 5. Проверка удаления несуществующего сайта
def test_delete_nonexistent_site(client):
    response = client.delete("/sites/9999")

    assert response.status_code == 404


# 6. Проверка получения пустой истории
def test_get_empty_history(client):
    create_response = client.post(
        "/sites",
        json={
            "name": "Google",
            "url": "https://www.google.com"
        }
    )

    site_id = create_response.json()["id"]

    response = client.get(f"/sites/{site_id}/history")

    assert response.status_code == 200
    assert response.json() == []


# 7. Проверка статистики сайта без проверок
def test_get_site_statistics(client):
    create_response = client.post(
        "/sites",
        json={
            "name": "Google",
            "url": "https://www.google.com"
        }
    )

    site_id = create_response.json()["id"]

    response = client.get(
        f"/sites/{site_id}/statistics"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["site_name"] == "Google"
    assert data["total_checks"] == 0
    assert data["successful_checks"] == 0
    assert data["failed_checks"] == 0
    assert data["availability_percent"] == 0


# 8. Проверка общей статистики
def test_get_global_statistics(client):
    response = client.get("/statistics")

    assert response.status_code == 200

    data = response.json()

    assert data["total_sites"] == 0
    assert data["total_checks"] == 0
    assert data["successful_checks"] == 0
    assert data["failed_checks"] == 0