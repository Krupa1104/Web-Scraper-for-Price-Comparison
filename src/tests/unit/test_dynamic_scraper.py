# tests/unit/test_dynamic_scraper.py

import pytest
from src.scraper.dynamic_scraper import fetch_dynamic_page, DynamicScraperError


def test_fetch_dynamic_page_success(monkeypatch):
    monkeypatch.setattr(
        "src.scraper.dynamic_scraper._fetch_with_playwright",
        lambda url, timeout: "<html>OK</html>"
    )
    html = fetch_dynamic_page("https://example.com")
    assert "<html" in html.lower()


def test_fallback_to_requests(monkeypatch):
    # Force Playwright fail
    monkeypatch.setattr(
        "src.scraper.dynamic_scraper._fetch_with_playwright",
        lambda url, t: (_ for _ in ()).throw(Exception("fail"))
    )

    # Force requests success
    monkeypatch.setattr(
        "requests.get",
        lambda url, timeout: type("Resp", (), {"text": "<html>OK</html>", "raise_for_status": lambda: None})
    )

    html = fetch_dynamic_page("https://example.com")
    assert "<html" in html.lower()


def test_invalid_url_raises():
    with pytest.raises(DynamicScraperError):
        fetch_dynamic_page("https://no.such.domain.zzz", timeout=1)
