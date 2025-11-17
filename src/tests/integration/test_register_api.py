# tests/integration/test_register_api.py

import pytest
from fastapi.testclient import TestClient
from src.api.register_api import app
from src.db import database

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_products(monkeypatch):
    """Mock DB to avoid touching real MongoDB."""
    class MockCollection:
        store = {}

        def delete_many(self, q):
            MockCollection.store = {}

        def find_one(self, q):
            return MockCollection.store.get(q.get("url"))

        def insert_one(self, doc):
            MockCollection.store[doc["url"]] = doc

    monkeypatch.setattr(database, "products_col", MockCollection())
    monkeypatch.setattr(database, "get_by_url", lambda url: MockCollection.store.get(url))


def test_register_valid_url():
    payload = {"url": "https://example.com/item/123"}
    resp = client.post("/v1/product", json=payload)

    assert resp.status_code == 201
    assert resp.json()["status"] == "registered"


def test_register_invalid_url():
    resp = client.post("/v1/product", json={"url": "bad-url"})
    assert resp.status_code == 422


def test_register_duplicate_url():
    payload = {"url": "https://example.com/item/x"}

    r1 = client.post("/v1/product", json=payload)
    assert r1.status_code == 201

    r2 = client.post("/v1/product", json=payload)
    assert r2.status_code == 409
