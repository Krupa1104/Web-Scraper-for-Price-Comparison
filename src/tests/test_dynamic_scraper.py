import pytest
from src.scraper.dynamic_scraper import fetch_dynamic_page, DynamicScraperError

@pytest.mark.parametrize("url", [
    "https://example.com"  # reliable test URL
])
def test_fetch_dynamic_page_success(url):
    html = fetch_dynamic_page(url)
    assert "<html" in html.lower()

def test_fetch_dynamic_page_invalid_url():
    with pytest.raises(DynamicScraperError):
        fetch_dynamic_page("https://nonexistent.thisshouldfail123.com", timeout=3)

def test_playwright_fallback(monkeypatch):
    monkeypatch.setattr("src.scraper.dynamic_scraper._fetch_with_playwright",
                        lambda url, timeout: (_ for _ in ()).throw(Exception("fail")))
    html = fetch_dynamic_page("https://example.com")
    assert "<html" in html.lower()