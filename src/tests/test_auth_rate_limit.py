# src/tests/test_auth_rate_limit.py
from fastapi.testclient import TestClient
from src.api.register_api import app

client = TestClient(app)
API_KEY = {"x-api-key": "ctrlfreaks123"}

def test_auth_missing_key():
    r = client.get("/v1/compare?url=https://amazon.in")
    assert r.status_code == 401
    assert r.json()["detail"] == "Invalid API Key"

def test_auth_valid_key():
    r = client.get("/v1/compare?url=https://amazon.in", headers=API_KEY)
    assert r.status_code != 401

def test_rate_limit():
    for _ in range(10):
        client.get("/v1/compare?url=https://amazon.in", headers=API_KEY)

    r = client.get("/v1/compare?url=https://amazon.in", headers=API_KEY)
    assert r.status_code == 429
    assert "Rate limit exceeded" in r.json()["detail"]