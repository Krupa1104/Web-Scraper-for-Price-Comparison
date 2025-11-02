
# src/tests/test_register_api.py
from fastapi.testclient import TestClient
from api.register_api import app
from db.database import db

# run these tests from ./src (so imports are module-local)
from fastapi.testclient import TestClient
from api.register_api import app
from db import database


client = TestClient(app)

def setup_function():

    # Clear DB before each test
    db._by_url.clear()

    # clear in-memory DB before each test
    database.db._by_url.clear()


def test_register_valid_url():
    payload = {"url": "https://www.example.com/product/123", "source": "example"}
    resp = client.post("/v1/product", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert "productId" in data
    assert data["status"] == "registered"

    stored = db.get_by_url("https://www.example.com/product/123")

    # stored in DB
    stored = database.db.get_by_url("https://www.example.com/product/123")

    assert stored is not None
    assert stored["product_id"].startswith("p_")

def test_register_invalid_url():
    payload = {"url": "not-a-valid-url", "source": "example"}
    resp = client.post("/v1/product", json=payload)

    assert resp.status_code == 422  # Pydantic URL validation
    assert db.get_by_url("not-a-valid-url") is None

    assert resp.status_code == 422 or resp.status_code == 400  # FastAPI/Pydantic validation returns 422
    # Ensure nothing stored
    assert database.db.get_by_url("not-a-valid-url") is None


def test_register_duplicate():
    payload = {"url": "https://www.example.com/item/dup", "source": "example"}
    r1 = client.post("/v1/product", json=payload)
    assert r1.status_code == 201
    r2 = client.post("/v1/product", json=payload)
    assert r2.status_code == 409
    assert r2.json()["detail"] == "Product already registered"
