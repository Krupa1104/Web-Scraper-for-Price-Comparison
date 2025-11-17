# tests/system/test_compare_api.py

from fastapi.testclient import TestClient
from src.api.register_api import app

client = TestClient(app)


def test_compare_api_missing_params():
    r = client.get("/v1/compare", headers={"x-api-key": "test"})
    assert r.status_code == 422
