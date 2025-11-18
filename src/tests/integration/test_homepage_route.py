from fastapi.testclient import TestClient
from src.api.register_api import app

client = TestClient(app)

def test_homepage_renders():
    r = client.get("/")
    assert r.status_code == 200

    # Relaxed checks because UI changed heavily
    assert "Web Scraper for Price Comparison" in r.text
    assert "Launch Demo" in r.text
