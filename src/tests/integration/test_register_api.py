# tests/integration/test_register_api.py

import pytest
from fastapi.testclient import TestClient
from src.api.register_api import app
from src.db import database
import src.api.register_api as register_api
import json

client = TestClient(app)


@pytest.fixture(autouse=True)
def mock_db(monkeypatch):

    class MockCollection:
        store = {}

        def delete_many(self, q):
            MockCollection.store = {}

        def find_one(self, q):
            if "url" in q:
                return MockCollection.store.get(q["url"])
            if "product_id" in q:
                for doc in MockCollection.store.values():
                    if doc["product_id"] == q["product_id"]:
                        return doc
            return None

        def insert_one(self, doc):
            MockCollection.store[doc["url"]] = doc

    mock = MockCollection()

    # Patch DB layer
    monkeypatch.setattr(database, "products_col", mock)

    # Patch inside register_api (VERY IMPORTANT)
    monkeypatch.setattr(register_api, "get_by_url",
        lambda url: MockCollection.store.get(url)
    )

    def mock_insert(product_id, url, source, title=None):
        doc = {
            "product_id": product_id,
            "url": url,
            "source": source,
            "title": title
        }
        MockCollection.store[url] = doc
        return doc

    monkeypatch.setattr(register_api, "insert_product", mock_insert)

    # Patch scrapers (avoid network calls)
    monkeypatch.setattr(register_api, "scrape_amazon",
                        lambda url: {"title": "Test Product", "price": 100, "source": "amazon"})
    monkeypatch.setattr(register_api, "scrape_flipkart",
                        lambda url: {"title": "Test Product", "price": 100, "source": "flipkart"})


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
    assert r1.json()["status"] == "registered"

    r2 = client.post("/v1/product", json=payload)
    assert r2.status_code == 200
    assert r2.json()["status"] == "already_registered"
