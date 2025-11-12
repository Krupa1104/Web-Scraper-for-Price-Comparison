import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_register_new_user():
    payload = {"username": "testuser", "password": "secure123"}
    response = client.post("/api/register", json=payload)
    assert response.status_code in [200, 201, 409]  # 409 if user exists

def test_login_valid_credentials():
    payload = {"username": "testuser", "password": "secure123"}
    response = client.post("/api/login", json=payload)
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_invalid_credentials():
    payload = {"username": "wronguser", "password": "badpass"}
    response = client.post("/api/login", json=payload)
    assert response.status_code == 401
