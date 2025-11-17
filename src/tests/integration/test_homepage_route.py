from fastapi.testclient import TestClient
from src.api.register_api import app

client = TestClient(app)

def test_homepage_renders():
    r = client.get("/")
    assert r.status_code == 200
    assert "<h1>Web Scraper for Price Comparison</h1>" in r.text
    assert "Launch Demo" in r.text
