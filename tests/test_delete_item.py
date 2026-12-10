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


def test_delete_removes_only_the_requested_item():
    duplicate = client.post("/items", json={"title": "Тестовий дублікат"}).json()
    original = client.post("/items", json={"title": "Практикум групи B"}).json()
    target = f"/items/{duplicate['id']}"

    result = client.delete(target)

    assert result.status_code == 204
    assert result.content == b""
    assert client.get(target).status_code == 404
    assert client.get("/items").json() == [original]
    assert client.delete(target).status_code == 404
