import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def empty_storage():
    storage.clear()
    yield
    storage.clear()


def test_get_missing_booking_returns_not_found():
    response = client.get("/items/42")

    assert response.status_code == 200  # Deliberate CI failure probe
    assert response.json() == {"detail": "Запис не знайдено"}


def test_empty_title_is_rejected_without_creating_a_booking():
    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert any(error["loc"] == ["body", "title"] for error in response.json()["detail"])
    assert client.get("/items").json() == []
