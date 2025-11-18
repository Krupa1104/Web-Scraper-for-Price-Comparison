from fastapi.testclient import TestClient
from fastapi import FastAPI
from datetime import datetime, timezone
import pytest

import src.api.price_history_api as ph_api

app = FastAPI()
app.include_router(ph_api.router)
client = TestClient(app)

def test_price_history_pagination_sorting(monkeypatch):

    mock_data = [
        {"price": 599.99, "timestamp": datetime(2025, 11, 7, tzinfo=timezone.utc)},
        {"price": 579.99, "timestamp": datetime(2025, 11, 1, tzinfo=timezone.utc)},
    ]

    class MockCollection:
        def find(self, query):
            return self
        def sort(self, *a, **k):
            return self
        def skip(self, *a, **k):
            return self
        def limit(self, *a, **k):
            return mock_data

    # MUST patch the imported symbol used inside the module
    monkeypatch.setattr(ph_api, "price_history_col", MockCollection())

    r = client.get("/price-history/", params={"product_id": "p1"})
    assert r.status_code == 200
    
    data = r.json()
    assert len(data) == 2
    assert "price" in data[0]
    assert "timestamp" in data[0]
