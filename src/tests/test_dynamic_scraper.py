# src/tests/test_dynamic_scraper.py
"""
Unit & integration tests for Dynamic Scraper (Playwright + fallback).
Covers success, failure, and fallback logic for WS-F-005 acceptance criteria.
"""

import pytest
from src.scraper.dynamic_scraper import fetch_dynamic_page, DynamicScraperError


@pytest.mark.timeout(10)
@pytest.mark.parametrize("url", ["https://example.com"])
def test_fetch_dynamic_page_success(url):
    """
    ✅ Test case 1: Fetch dynamic page successfully using Playwright or fallback.
    The response should contain valid HTML.
    """
    html = fetch_dynamic_page(url)
    assert isinstance(html, str)
    assert "<html" in html.lower()


def test_fetch_dynamic_page_invalid_url():
    """
    ❌ Test case 2: Invalid/nonexistent URL should raise DynamicScraperError.
    """
    with pytest.raises(DynamicScraperError):
        fetch_dynamic_page("https://nonexistent.thisshouldfail123.com", timeout=3)


def test_playwright_fallback(monkeypatch):
    """
    ✅ Test case 3: Simulate Playwright failure and ensure fallback via requests works.
    """
    # Force the Playwright async fetcher to raise an error
    monkeypatch.setattr(
        "src.scraper.dynamic_scraper._fetch_with_playwright",
        lambda url, timeout: (_ for _ in ()).throw(Exception("Simulated Playwright failure"))
    )

    # Call the main fetch function — should fall back to requests
    html = fetch_dynamic_page("https://example.com")
    assert isinstance(html, str)
    assert "<html" in html.lower()
