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


@pytest.fixture
def booking():
    response = client.post(
        "/items",
        json={"title": "Семінар групи A", "description": "Потрібен проєктор"},
    )
    assert response.status_code == 201
    return response.json()


def test_patch_changes_only_the_supplied_field(booking):
    path = f"/items/{booking['id']}"
    result = client.patch(path, json={"status": "done"})
    expected = {**booking, "status": "done"}

    assert result.status_code == 200
    assert result.json() == expected
    assert client.get(path).json() == expected
    assert client.get("/items").json() == [expected]


def test_patch_replaces_title_and_clears_description(booking):
    result = client.patch(
        f"/items/{booking['id']}", json={"title": "Практикум", "description": ""}
    )

    assert result.status_code == 200
    assert result.json() == {**booking, "title": "Практикум", "description": ""}


def test_patch_missing_item_returns_not_found():
    assert client.patch("/items/42", json={"status": "done"}).status_code == 404


@pytest.mark.parametrize(
    "invalid",
    [{"title": ""}, {"status": "unknown"}, {"description": None}, {"id": 7}],
)
def test_invalid_patch_does_not_modify_item(booking, invalid):
    path = f"/items/{booking['id']}"

    assert client.patch(path, json=invalid).status_code == 422
    assert client.get(path).json() == booking


def test_empty_patch_keeps_item_unchanged(booking):
    result = client.patch(f"/items/{booking['id']}", json={})

    assert result.status_code == 200
    assert result.json() == booking
