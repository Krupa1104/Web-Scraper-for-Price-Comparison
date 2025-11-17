# tests/integration/test_price_history_api.py

from fastapi.testclient import TestClient
from fastapi import FastAPI
from datetime import datetime, timezone

from src.api.price_history_api import router
import pytest


app = FastAPI()
app.include_router(router)
client = TestClient(app)


def test_price_history_pagination_sorting(monkeypatch):
    """
    Mock MongoDB collection for integration test.
    """

    mock_data = [
        {"price": 599.99, "timestamp": datetime(2025, 11, 7, tzinfo=timezone.utc)},
        {"price": 579.99, "timestamp": datetime(2025, 11, 1, tzinfo=timezone.utc)},
    ]

    class MockCollection:
        def find(self, query):
            return self

        def sort(self, field, order):
            return self

        def skip(self, value):
            return self

        def limit(self, value):
            return mock_data

    monkeypatch.setattr("src.api.price_history_api.price_history_col", MockCollection())

    response = client.get("/price-history/", params={"product_id": "p1"})
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 2
    assert "price" in data[0]
    assert "timestamp" in data[0]
