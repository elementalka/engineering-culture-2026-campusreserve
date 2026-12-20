import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_store():
    storage.clear()
    yield
    storage.clear()


@pytest.mark.parametrize("path", ["/reports/export.csv", "/items/export"])
def test_export_serializes_titles_and_filters_by_status(path):
    title = 'Аудиторія, "Практикум"'
    assert client.post("/items", json={"title": title, "status": "done"}).status_code == 201
    assert client.post("/items", json={"title": "Інша заявка"}).status_code == 201

    response = client.get(path, params={"status": "done"})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    records = list(csv.DictReader(io.StringIO(response.text)))
    assert len(records) == 1
    assert records[0]["title"] == title
    assert records[0]["status"] == "done"


def test_export_is_read_only(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert client.get("/reports/export.csv").status_code == 200
    assert client.get("/reports/export.csv", params={"filename": "sample.csv"}).status_code == 422
    assert not list(tmp_path.iterdir())


def test_summary_counts_by_status():
    client.post("/items", json={"title": "Кімната", "status": "done"})
    client.post("/items", json={"title": "Лабораторія", "status": "done"})
    assert client.get("/reports/summary").json() == {"done": 2}
