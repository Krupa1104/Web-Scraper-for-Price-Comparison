import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

@pytest.fixture
def sample_payload():
    return {"product_name": "iphone 15"}

def test_compare_api_success(sample_payload):
    response = client.post("/api/compare", json=sample_payload)
    assert response.status_code == 200
    data = response.json()
    assert "amazon" in data
    assert "flipkart" in data
    assert isinstance(data["amazon"], dict)
    assert isinstance(data["flipkart"], dict)

def test_compare_api_missing_product_name():
    response = client.post("/api/compare", json={})
    assert response.status_code == 422  # validation error from FastAPI
