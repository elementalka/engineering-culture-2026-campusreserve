from dataclasses import replace

from fastapi.testclient import TestClient

from app import summary
from app.main import app
from app.storage import storage


def test_summary_requires_configured_key(monkeypatch):
    monkeypatch.setattr(summary, "settings", replace(summary.settings, internal_api_key=""))
    assert TestClient(app).get("/summary").status_code == 401


def test_summary_accepts_only_current_key(monkeypatch):
    monkeypatch.setattr(
        summary, "settings", replace(summary.settings, internal_api_key="fixture-current")
    )
    client = TestClient(app)
    storage.clear()
    try:
        assert client.post("/items", json={"title": "Тестове бронювання"}).status_code == 201
        assert client.get("/summary").status_code == 401
        assert client.get("/summary", headers={"X-Internal-Key": "fixture-old"}).status_code == 401
        response = client.get("/summary", headers={"X-Internal-Key": "fixture-current"})
        assert response.status_code == 200
        assert "Записів: 1" in response.text
        assert "Тестове бронювання" in response.text
    finally:
        storage.clear()
