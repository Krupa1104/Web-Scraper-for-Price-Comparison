"""
Unit tests for Flipkart Scraper
Covers WS-F-004 / WS-F-005 / WS-F-007 acceptance criteria.
"""

import pytest
from src.scraper.flipkart_scraper import scrape_flipkart, parse_flipkart_page, ScraperError


# --- Fixtures with mock HTML ---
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


# --- Tests ---

def test_parse_valid_flipkart_html():
    """✅ Test case 1: Valid Flipkart HTML returns correct structured JSON."""
    result = parse_flipkart_page(MOCK_HTML_VALID)
    assert result["title"] == "Apple iPhone 15 (128 GB)"
    assert result["price"] == 79999.0
    assert result["seller"] == "APPLE AUTHORIZED SELLER"
    assert result["currency"] == "INR"
    assert result["source"] == "flipkart"


def test_parse_html_without_seller_fallback():
    """✅ Test case 2: Missing seller field defaults to 'Flipkart Seller'."""
    result = parse_flipkart_page(MOCK_HTML_NO_SELLER)
    assert result["seller"] == "Flipkart Seller"   # 🔹 updated expected value
    assert isinstance(result["price"], float)
    assert result["title"].startswith("Samsung")


def test_parse_invalid_html_raises_error():
    """❌ Test case 3: Missing required fields raises ScraperError."""
    with pytest.raises(ScraperError):
        parse_flipkart_page(MOCK_HTML_INVALID)


def test_invalid_url_raises_error(monkeypatch):
    """❌ Test case 4: Non-Flipkart URLs should raise validation error."""
    with pytest.raises(ScraperError):
        scrape_flipkart("https://amazon.in/some-product")
