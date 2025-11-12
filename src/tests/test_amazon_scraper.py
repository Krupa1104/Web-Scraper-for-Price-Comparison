# src/tests/test_amazon_scraper_all.py
import pytest
from src.scraper import amazon_scraper as amz


def test_price_currency_extraction_basic():
    """Ensure legacy price extractor works."""
    price, cur = amz._extract_price_and_currency_from_text("₹1,234.56")
    assert price == 1234.56
    assert cur == "INR"

    price, cur = amz._extract_price_and_currency_from_text("$99.99")
    assert price == 99.99
    assert cur == "USD"

def test_clean_text_variants():
    assert amz._clean_text("  Test Value ") == "Test Value"
    assert amz._clean_text("") is None
    assert amz._clean_text(None) is None

def test_parse_amazon_page_with_basic_html():
    html = """
    <html>
      <span id='productTitle'>Laptop ABC</span>
      <span class='a-price-whole'>₹49,999</span>
      <div id='bylineInfo'>Amazon Seller</div>
    </html>
    """
    result = amz.parse_amazon_page(html)
    assert result["title"] == "Laptop ABC"
    assert result["price"] == 49999.0
    assert result["seller"] == "Amazon Seller"

def test_scrape_amazon_invalid_url(monkeypatch):
    """Ensure invalid URL raises error."""
    with pytest.raises(Exception):
        amz.scrape_amazon("https://flipkart.com/product123")

def test_scrape_amazon_mock(monkeypatch):
    """Mock network call and ensure parser works."""
    monkeypatch.setattr(amz, "fetch_page", lambda url: "<html><span id='productTitle'>Mock</span><span class='a-price-whole'>₹999</span></html>")
    res = amz.scrape_amazon("https://amazon.in/item/mock123")
    assert res["price"] == 999.0
    assert "title" in res

def test_parse_amazon_page_missing_price_raises():
    html = """
    <html><span id='productTitle'>Sample Product</span></html>
    """
    with pytest.raises(Exception):
        amz.parse_amazon_page(html)


