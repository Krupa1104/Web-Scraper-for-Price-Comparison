# src/tests/test_price_history_api.py
from fastapi.testclient import TestClient
from src.api.price_history_api import router
from fastapi import FastAPI

app = FastAPI()
app.include_router(router)
client = TestClient(app)

def test_price_history_pagination_sorting(monkeypatch):
    # Mock DB connection for test
    class MockCursor:
        def execute(self, query, params): pass
        def fetchall(self):
            return [
                {"price": 599.99, "timestamp": "2025-11-07T18:20:00Z"},
                {"price": 579.99, "timestamp": "2025-11-01T14:32:00Z"},
            ]
        def close(self): pass

    class MockConn:
        def cursor(self, dictionary=False): return MockCursor()
        def close(self): pass

    def mock_get_db_connection(): return MockConn()

    monkeypatch.setattr("src.api.price_history_api.get_db_connection", mock_get_db_connection)

    response = client.get("/price-history", params={"product_id": 1, "page": 1, "limit": 2, "sort": "desc"})

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2
    assert "price" in data[0]
    assert "timestamp" in data[0]