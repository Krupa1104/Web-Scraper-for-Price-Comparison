# tests/test_amazon_scraper.py
import pytest
from src.scraper import amazon_scraper as amz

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
    assert result["title"] == "Test Product"
    assert result["seller"] == "Test Seller"

def test_extract_product_info_none_html():
    result = amz.extract_product_info(None)
    assert result["title"] is None
    assert result["price"] is None
    assert result["currency"] is None
    assert result["seller"] is None
