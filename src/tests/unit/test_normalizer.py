import pytest
from src.normalizer import (
    convert_currency,
    normalize_units,
    product_hash,
    remove_duplicates
)

@pytest.mark.parametrize("input_str,expected", [
    ("₹1,234.56", "$14.81"),
    ("$12.34", "$12.34"),
    ("₹100", "₹100.00"),
    (None, None),
    ("Invalid", "Invalid"),
])
def test_convert_currency(input_str, expected):
    assert convert_currency(input_str) == expected


def test_convert_currency_zero_cases():
    assert convert_currency("₹0") == "₹0.00"
    assert convert_currency("$0") == "$0.00"


def test_convert_currency_low_inr_no_conversion():
    """INR < 1000 should NOT convert to USD."""
    assert convert_currency("₹999", to_currency="USD") == "₹999.00"


@pytest.mark.parametrize("input_unit,expected", [
    ("kgs", "kg"),
    ("GRAMS", "g"),
    ("Lb", "lb"),
    ("pounds", "lb"),
    ("unknown", "unknown"),
    (None, None),
])
def test_normalize_units(input_unit, expected):
    assert normalize_units(input_unit) == expected


def test_product_hash_uniqueness():
    prod1 = {"title": "A Product", "price": "₹1000", "specs": {"weight": "1kg"}}
    prod2 = {"title": "A Product", "price": "₹1000", "specs": {"weight": "1kg"}}
    prod3 = {"title": "A Product", "price": "₹1000", "specs": {"weight": "2kg"}}
    assert product_hash(prod1) == product_hash(prod2)
    assert product_hash(prod1) != product_hash(prod3)


def test_remove_duplicates():
    prod1 = {"title": "A Product", "price": "₹1000", "specs": {"weight": "1kg"}}
    prod2 = {"title": "A Product", "price": "₹1000", "specs": {"weight": "1kg"}}
    prod3 = {"title": "Another Product", "price": "$12", "specs": {"weight": "500g"}}
    unique = remove_duplicates([prod1, prod2, prod3])
    assert len(unique) == 2
    assert prod1 in unique and prod3 in unique
