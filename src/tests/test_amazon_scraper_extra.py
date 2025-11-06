# tests/test_amazon_scraper_extra.py
import pytest
from src.scraper import amazon_scraper as amz

# -------------------------------
# Tests for _extract_price_and_currency_from_text edge cases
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

# Additional numeric-only price & symbol fallback
@pytest.mark.parametrize("text,expected_price,expected_currency", [
    ("9876", 9876.0, None),        # numeric-only
    ("¥9876", 9876.0, "JPY"),      # JPY symbol
])
def test_extract_price_currency_additional(text, expected_price, expected_currency):
    price, currency = amz._extract_price_and_currency_from_text(text)
    assert price == expected_price
    assert currency == expected_currency

# -------------------------------
# Tests for _clean_text edge cases
# -------------------------------
@pytest.mark.parametrize("input_text,expected", [
    (None, None),
    ("", None),
    ("   ", None),
    ("\n\tSome Text  ", "Some Text"),
])
def test_clean_text(input_text, expected):
    assert amz._clean_text(input_text) == expected

# -------------------------------
# Tests for _parse_with_bs4 edge HTML
# -------------------------------
def test_parse_with_bs4_no_title_no_seller():
    html = "<html></html>"
    res = amz._parse_with_bs4(html)
    assert res["title"] is None
    assert res["raw_price_text"] is None
    assert res["seller"] is None

def test_parse_with_bs4_only_title():
    html = "<html><span id='productTitle'>Just Title</span></html>"
    res = amz._parse_with_bs4(html)
    assert res["title"] == "Just Title"
    assert res["seller"] is None

def test_parse_with_bs4_seller_fallbacks():
    html1 = "<html><span id='bylineInfo'>Byline Seller</span></html>"
    html2 = "<html><div id='merchant-info'>Merchant Seller</div></html>"
    html3 = "<html><a id='sellerProfileTriggerId'>Trigger Seller</a></html>"
    html4 = '<html><span data-a-color="price">€99.99</span></html>'

    res1 = amz._parse_with_bs4(html1)
    res2 = amz._parse_with_bs4(html2)
    res3 = amz._parse_with_bs4(html3)
    res4 = amz._parse_with_bs4(html4)

    assert res1["seller"] == "Byline Seller"
    assert res2["seller"] == "Merchant Seller"
    assert res3["seller"] == "Trigger Seller"
    assert res4["raw_price_text"] == "€99.99"

# -------------------------------
# Tests for scrape_amazon fallback paths
# -------------------------------
def test_scrape_amazon_requests_and_playwright_fail(monkeypatch):
    monkeypatch.setattr(amz, "_scrape_via_requests", lambda url, timeout=5.0: (_ for _ in ()).throw(Exception("fail")))
    monkeypatch.setattr(amz, "_scrape_via_playwright", lambda url, timeout=5.0: (_ for _ in ()).throw(Exception("fail")))
    monkeypatch.setattr(amz, "PLAYWRIGHT_AVAILABLE", True)
    result = amz.scrape_amazon("http://fakeurl.com")
    assert result["title"] is None
    assert result["price"] is None
    assert result["currency"] is None
    assert result["seller"] is None

def test_scrape_amazon_playwright_only(monkeypatch):
    monkeypatch.setattr(amz, "_scrape_via_playwright", lambda url, timeout=5.0: {
        "title": "PW Title", "raw_price_text": "$9.99", "seller": "PW Seller"
    })
    monkeypatch.setattr(amz, "PLAYWRIGHT_AVAILABLE", True)
    result = amz.scrape_amazon("http://fakeurl.com", use_playwright=True)
    assert result["title"] == "PW Title"
    assert result["price"] == 9.99
    assert result["currency"] == "USD"
    assert result["seller"] == "PW Seller"

def test_scrape_amazon_requests_succeeds(monkeypatch):
    monkeypatch.setattr(amz, "_scrape_via_requests", lambda url, timeout=5.0: {
        "title": "Req Title", "raw_price_text": "₹123", "seller": "Req Seller"
    })
    result = amz.scrape_amazon("http://fakeurl.com", use_playwright=False)
    assert result["title"] == "Req Title"
    assert result["price"] == 123
    assert result["currency"] == "INR"
    assert result["seller"] == "Req Seller"

# -------------------------------
# Extra tests to increase coverage >90%
# -------------------------------
def test_extract_price_currency_no_currency():
    text = "9999"
    price, currency = amz._extract_price_and_currency_from_text(text)
    assert price == 9999
    assert currency is None

def test_scrape_amazon_elapsed_seconds(monkeypatch):
    monkeypatch.setattr(amz, "_scrape_via_requests", lambda url, timeout=5.0: {
        "title": "Test", "raw_price_text": "$1", "seller": "Seller"
    })
    result = amz.scrape_amazon("http://fakeurl.com")
    assert "elapsed_seconds" in result
    assert isinstance(result["elapsed_seconds"], float)

def test_scrape_amazon_playwright_not_available(monkeypatch):
    monkeypatch.setattr(amz, "PLAYWRIGHT_AVAILABLE", False)
    monkeypatch.setattr(amz, "_scrape_via_requests", lambda url, timeout=5.0: {
        "title": "Fallback", "raw_price_text": "$10", "seller": "Seller"
    })
    result = amz.scrape_amazon("http://fakeurl.com", use_playwright=True)
    assert result["title"] == "Fallback"
    assert result["price"] == 10
    assert result["currency"] == "USD"
    assert result["seller"] == "Seller"

# -------------------------------
# Cover remaining uncovered lines in amazon_scraper.py
# -------------------------------
def test_playwright_import_failure(monkeypatch):
    monkeypatch.setattr(amz, "PLAYWRIGHT_AVAILABLE", False)
    monkeypatch.setattr(amz, "_scrape_via_requests", lambda url, timeout=5.0: {
        "title": "Fallback Title", "raw_price_text": "$11", "seller": "Fallback Seller"
    })
    result = amz.scrape_amazon("http://fakeurl.com", use_playwright=True)
    assert result["title"] == "Fallback Title"
    assert result["price"] == 11
    assert result["currency"] == "USD"
    assert result["seller"] == "Fallback Seller"

def test_scrape_via_playwright_exception(monkeypatch):
    monkeypatch.setattr(amz, "PLAYWRIGHT_AVAILABLE", True)
    monkeypatch.setattr(amz, "_scrape_via_playwright", lambda url, timeout=5.0: (_ for _ in ()).throw(Exception("PW fail")))
    monkeypatch.setattr(amz, "_scrape_via_requests", lambda url, timeout=5.0: {
        "title": "Recovered Title", "raw_price_text": "$12", "seller": "Recovered Seller"
    })
    result = amz.scrape_amazon("http://fakeurl.com", use_playwright=True)
    assert result["title"] == "Recovered Title"
    assert result["price"] == 12
    assert result["currency"] == "USD"
    assert result["seller"] == "Recovered Seller"

def test_scrape_amazon_requests_and_playwright_fail_with_fallback(monkeypatch):
    monkeypatch.setattr(amz, "_scrape_via_requests", lambda url, timeout=5.0: (_ for _ in ()).throw(Exception("Req fail")))
    monkeypatch.setattr(amz, "_scrape_via_playwright", lambda url, timeout=5.0: (_ for _ in ()).throw(Exception("PW fail")))
    monkeypatch.setattr(amz, "PLAYWRIGHT_AVAILABLE", True)
    result = amz.scrape_amazon("http://fakeurl.com", use_playwright=True)
    assert result["title"] is None
    assert result["price"] is None
    assert result["currency"] is None
    assert result["seller"] is None
