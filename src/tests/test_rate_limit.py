import pytest
from fastapi.testclient import TestClient
from src.main import app
import time

client = TestClient(app)

def test_rate_limit_exceeded():
    for i in range(6):  # assume your limit is 5 requests/minute
        response = client.get("/api/compare?product_name=iphone")
        if i < 5:
            assert response.status_code == 200
        else:
            assert response.status_code == 429  # Too Many Requests

def test_rate_limit_reset_after_wait():
    time.sleep(60)  # wait for the limit window to reset
    response = client.get("/api/compare?product_name=iphone")
    assert response.status_code == 200
