# src/tests/test_amazon_scraper_all.py
import pytest
from src.scraper import amazon_scraper as amz

# -------------------------------
# Core parsing + cleaning tests
# -------------------------------
@pytest.mark.parametrize("text,expected_price,expected_currency", [
    ("₹1,234.56", 1234.56, "INR"),
    ("$12.34", 12.34, "USD"),
    ("12.34 USD", 12.34, "USD"),
    ("12,345 EUR", 12345.0, "EUR"),
    ("123.45 GBP", 123.45, "GBP"),
    ("¥9876", 9876.0, "JPY"),
    ("NoPriceHere", None, None),
    ("", None, None),
    (None, None, None),
])
def test_extract_price_currency(text, expected_price, expected_currency):
    price, currency = amz._extract_price_and_currency_from_text(text)
    assert price == expected_price
    assert currency == expected_currency

@pytest.mark.parametrize("input_text,expected", [
    (None, None),
    ("", None),
    ("   ", None),
    ("\n\tSome Text  ", "Some Text"),
])
def test_clean_text(input_text, expected):
    assert amz._clean_text(input_text) == expected


# -------------------------------
# HTML parsing tests
# -------------------------------
def test_parse_with_bs4_variants():
    html1 = "<html><span id='productTitle'>Title</span></html>"
    html2 = "<html><div id='merchant-info'>Seller</div></html>"
    html3 = "<html><span data-a-color='price'>€99.99</span></html>"

    res1 = amz._parse_with_bs4(html1)
    res2 = amz._parse_with_bs4(html2)
    res3 = amz._parse_with_bs4(html3)

    assert res1["title"] == "Title"
    assert res2["seller"] == "Seller"
    assert res3["raw_price_text"] == "€99.99"


# -------------------------------
# Integration-style tests (scrape_amazon)
# -------------------------------
def test_scrape_amazon_requests_success(monkeypatch):
    monkeypatch.setattr(amz, "_scrape_via_requests",
                        lambda url, timeout=5.0: {"title": "T", "raw_price_text": "$10", "seller": "S"})
    res = amz.scrape_amazon("http://fakeurl.com")
    assert res["price"] == 10
    assert res["currency"] == "USD"


def test_scrape_amazon_playwright_fallback(monkeypatch):
    monkeypatch.setattr(amz, "PLAYWRIGHT_AVAILABLE", False)
    monkeypatch.setattr(amz, "_scrape_via_requests",
                        lambda url, timeout=5.0: {"title": "Fallback", "raw_price_text": "$1", "seller": "Seller"})
    res = amz.scrape_amazon("http://fakeurl.com", use_playwright=True)
    assert res["price"] == 1
    assert res["currency"] == "USD"


# -------------------------------
# extract_product_info tests
# -------------------------------
def test_extract_product_info_basic():
    html = "<html><span id='productTitle'>Test</span><span id='bylineInfo'>Seller</span><span id='priceblock_ourprice'>$9.99</span></html>"
    result = amz.extract_product_info(html)
    assert result["title"] == "Test"
    assert result["price"] == 9.99
    assert result["currency"] == "USD"
    assert result["seller"] == "Seller"

def test_extract_product_info_missing_price():
    html = "<html><span id='productTitle'>Test Product</span><span id='bylineInfo'>Test Seller</span></html>"
    result = amz.extract_product_info(html)
    assert result["price"] is None

def test_extract_product_info_none_html():
    result = amz.extract_product_info(None)
    assert result["title"] is None
    assert result["price"] is None
