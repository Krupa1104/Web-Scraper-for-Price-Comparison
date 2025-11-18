from fastapi.testclient import TestClient
from src.api.register_api import app

client = TestClient(app)

def test_missing_api_key_returns_401():
    r = client.get("/v1/compare?product_id=p1&url=https://amazon.com/x")
    assert r.status_code == 401
