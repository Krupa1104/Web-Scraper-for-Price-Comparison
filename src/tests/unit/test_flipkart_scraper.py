import pytest
from src.scraper.flipkart_scraper import (
    scrape_flipkart,
    parse_flipkart_page,
    ScraperError
)

# Fixtures
MOCK_HTML_VALID = """
<html>
  <body>
    <span class="B_NuCI">Apple iPhone 15 (128 GB)</span>
    <div class="_30jeq3 _16Jk6d">₹79,999</div>
    <div class="_1RLviY">APPLE AUTHORIZED SELLER</div>
  </body>
</html>
"""

MOCK_HTML_NO_SELLER = """
<html>
  <body>
    <span class="B_NuCI">Samsung Galaxy S23 Ultra</span>
    <div class="_30jeq3 _16Jk6d">₹1,24,999</div>
  </body>
</html>
"""

MOCK_HTML_INVALID = "<html><body><div>No valid elements</div></body></html>"


def test_parse_valid_flipkart_html():
    result = parse_flipkart_page(MOCK_HTML_VALID)
    assert result["title"] == "Apple iPhone 15 (128 GB)"
    assert result["price"] == 79999.0
    assert result["seller"] == "APPLE AUTHORIZED SELLER"
    assert result["currency"] == "INR"
    assert result["source"] == "flipkart"


def test_parse_html_without_seller_fallback():
    result = parse_flipkart_page(MOCK_HTML_NO_SELLER)
    assert result["seller"] == "Flipkart Seller"
    assert result["title"].startswith("Samsung")
    assert isinstance(result["price"], float)


def test_parse_invalid_html_raises_error():
    with pytest.raises(ScraperError):
        parse_flipkart_page(MOCK_HTML_INVALID)


def test_invalid_url_raises_error():
    with pytest.raises(ScraperError):
        scrape_flipkart("https://amazon.in/some-product")


def test_scrape_flipkart_mock(monkeypatch):
    """Ensures fetch_page is used and parse works."""
    monkeypatch.setattr(
        "src.scraper.flipkart_scraper.fetch_page",
        lambda url: MOCK_HTML_VALID
    )
    data = scrape_flipkart("https://flipkart.com/product/123")
    assert data["price"] == 79999.0
    assert data["source"] == "flipkart"
