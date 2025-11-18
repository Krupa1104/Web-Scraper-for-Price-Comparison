from fastapi.testclient import TestClient
from src.api.register_api import app

client = TestClient(app)

def test_compare_requires_api_key():
    r = client.get("/v1/compare?product_id=p1&url=https://amazon.com/x")
    assert r.status_code == 401
