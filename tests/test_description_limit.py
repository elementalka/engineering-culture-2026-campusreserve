from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage


def test_description_limit_is_shared_by_create_and_update():
    storage.clear()
    try:
        client = TestClient(app)
        valid = {"title": "Навчальна заявка", "description": "а" * 1000}
        item = client.post("/items", json=valid)
        assert item.status_code == 201
        route = f"/items/{item.json()['id']}"
        invalid = {**valid, "description": "а" * 1001}
        assert client.post("/items", json=invalid).status_code == 422
        assert client.patch(route, json={"description": invalid["description"]}).status_code == 422
        assert client.get(route).json()["description"] == valid["description"]
    finally:
        storage.clear()
