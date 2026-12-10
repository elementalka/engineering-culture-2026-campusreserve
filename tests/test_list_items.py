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


@pytest.mark.parametrize(
    ("sort", "expected"),
    [
        ("created_at", ["Семінар", "Практикум"]),
        ("-created_at", ["Практикум", "Семінар"]),
    ],
)
def test_filter_combines_with_sort_in_both_directions(sort, expected):
    client.post("/items", json={"title": "Семінар", "status": "done"})
    client.post("/items", json={"title": "Консультація", "status": "new"})
    client.post("/items", json={"title": "Практикум", "status": "done"})

    result = client.get("/items", params={"sort": sort, "status": "done"})

    assert result.status_code == 200
    assert [booking["title"] for booking in result.json()] == expected


def test_unknown_status_returns_a_validation_error():
    result = client.get("/items", params={"status": "unknown"})

    assert result.status_code == 422
    assert result.json()["detail"][0]["loc"] == ["query", "status"]


def test_double_minus_is_not_a_valid_sort_direction():
    result = client.get("/items", params={"sort": "--created_at"})

    assert result.status_code == 422
