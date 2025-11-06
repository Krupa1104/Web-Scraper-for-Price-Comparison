# tests/test_amazon_scraper_final.py
import pytest
from src.scraper import amazon_scraper as amz

def test_clean_text_none_returns_none():
    assert amz._clean_text(None) is None
    assert amz._clean_text("") is None
    assert amz._clean_text("   ") is None
    assert amz._clean_text("\n  test  ") == "test"
