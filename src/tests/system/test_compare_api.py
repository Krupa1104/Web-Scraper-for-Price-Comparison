# tests/system/test_compare_api.py

from fastapi.testclient import TestClient
import src.api.compare_api as compare_api
from src.api.register_api import app

client = TestClient(app)


def test_compare_api_missing_params(monkeypatch):
    """
    Must return 422 because no product_id or url is provided.
    But we must patch rate limiter to avoid unwanted errors.
    """

    # Disable rate limiter for this test
    monkeypatch.setattr(compare_api, "rate_limiter", lambda *args, **kwargs: None)

    # Disable API key validation for this test
    monkeypatch.setattr(compare_api, "validate_api_key", lambda *args, **kwargs: True)

    r = client.get("/v1/compare", headers={"x-api-key": "test"})
    assert r.status_code == 422
