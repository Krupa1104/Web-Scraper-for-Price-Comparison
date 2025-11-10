# src/tests/test_register_api.py
"""
Tests for FastAPI Register API (WS-F-001)
Validates URL input, duplicate detection, and MongoDB persistence.
"""

import pytest
from fastapi.testclient import TestClient
from src.api.register_api import app
from src.db import database

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_mongo_before_each():
    """Clear the MongoDB collection before each test."""
    database.products_col.delete_many({})

def test_register_valid_url():
    """✅ Registering a valid product URL should return 201."""
    payload = {"url": "https://www.example.com/product/123", "source": "example"}
    resp = client.post("/v1/product", json=payload)

    assert resp.status_code == 201
    data = resp.json()
    assert "productId" in data
    assert data["status"] == "registered"

    # Verify data is stored in MongoDB
    stored = database.get_by_url(payload["url"])
    assert stored is not None
    assert stored["url"] == payload["url"]

def test_register_invalid_url():
    """❌ Invalid URL should fail validation (Pydantic HttpUrl)."""
    payload = {"url": "not-a-valid-url", "source": "example"}
    resp = client.post("/v1/product", json=payload)
    assert resp.status_code == 422  # FastAPI/Pydantic validation

    # Ensure nothing stored in DB
    stored = database.get_by_url(payload["url"])
    assert stored is None

def test_register_duplicate_url():
    """❌ Registering the same URL twice should return 409."""
    payload = {"url": "https://www.example.com/item/dup", "source": "example"}

    # First registration → OK
    r1 = client.post("/v1/product", json=payload)
    assert r1.status_code == 201

    # Duplicate registration → Conflict
    r2 = client.post("/v1/product", json=payload)
    assert r2.status_code == 409
    assert r2.json()["detail"] == "Product already registered"

def test_register_without_source():
    """✅ Source is optional — API should handle missing field gracefully."""
    payload = {"url": "https://www.example.com/item/optional-source"}
    resp = client.post("/v1/product", json=payload)

    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "registered"
    assert "source" in data  # even if None