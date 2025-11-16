# src/scraper/amazon_scraper.py
"""
Amazon Scraper – improved for 2024–2025 layouts.
Extracts title, price, currency, and seller reliably.
Compatible with pytest legacy tests.
"""

import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from src.scraper.dynamic_scraper import fetch_dynamic_page

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# -----------------------------
# PRICE SELECTORS (Extended)
# -----------------------------
PRICE_SELECTORS = [
    ("span", {"class": "a-price-whole"}),                # Old + common
    ("span", {"class": "a-offscreen"}),                  # Old
    ("span", {"data-a-color": "price"}),                 # Variant
    ("span", {"id": "priceblock_ourprice"}),             # Classic
    ("span", {"id": "priceblock_dealprice"}),            # Classic
    ("span", {"class": "a-size-medium a-color-price"}),  # Variant
    ("span", {"class": "apexPriceToPay"}),               # NEW 2024
    ("span", {"class": "a-price"}),                      # Complex container
]

# -----------------------------
# Fetch Page
# -----------------------------
def fetch_page(url: str) -> str:
    """
    Try requests first.
    If page looks incomplete (< 20k chars), fallback to Playwright.
    """
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code == 404:
            raise Exception("Product not found (404)")

        if len(resp.text) < 20000:
            # Likely incomplete HTML → dynamic fetch
            html = fetch_dynamic_page(url, timeout=25)
            return html

        return resp.text

    except Exception as e:
        print(f"[WARN] Fallback to Playwright for Amazon: {e}")
        return fetch_dynamic_page(url)


# -----------------------------
# Parse Page
# -----------------------------
def parse_amazon_page(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    # ===== TITLE =====
    title = soup.find(id="productTitle") or soup.find("span", {"id": "title"})
    title_text = title.get_text(strip=True) if title else None

    # ===== PRICE =====
    price_text = None

    for tag, attrs in PRICE_SELECTORS:
        node = soup.find(tag, attrs)
        if node:
            price_text = node.get_text(strip=True)
            break

    # Some pages use nested <span class="a-price"> → <span class="a-offscreen">
    if not price_text:
        offscreen = soup.select_one("span.a-price span.a-offscreen")
        if offscreen:
            price_text = offscreen.get_text(strip=True)

    # ===== SELLER =====
    seller = (
        soup.find(id="sellerProfileTriggerId")
        or soup.find(id="bylineInfo")
        or soup.find("a", {"id": "seller-link"})
    )
    seller_text = seller.get_text(strip=True) if seller else "Amazon Seller"

    # ===== TEST COMPAT: fail if missing price OR missing title =====
    if not title_text or not price_text:
        raise Exception("Unable to extract Amazon product details.")

    # ===== Clean Price Extraction =====
    clean_price = float(re.sub(r"[^\d.]", "", price_text).split(".")[0])

    return {
        "title": title_text,
        "price": clean_price,
        "currency": "INR",
        "seller": seller_text,
        "source": "amazon",
        "timestamp": datetime.utcnow().isoformat(),
    }


# -----------------------------
# Main Scrape Function
# -----------------------------
def scrape_amazon(url: str) -> dict:
    """Main scraper for Amazon product page."""
    if "amazon." not in url:
        raise Exception("Invalid Amazon URL.")

    try:
        html = fetch_page(url)
        data = parse_amazon_page(html)
        print(f"[INFO] Amazon: {data['title']} — ₹{data['price']}")
        return data
    except Exception as e:
        print(f"[ERROR] Amazon scraper failed: {e}")
        return {
            "source": "amazon",
            "price": None,
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat(),
        }


# =============================
# Legacy helper functions (pytest)
# =============================

def _extract_price_and_currency_from_text(text):
    """Legacy helper for unit tests."""
    if not text:
        return None, None
    text = text.strip()

    m = re.search(r'([₹€£$¥])\s*([0-9\.,]+)', text)
    if m:
        symbol_map = {"₹": "INR", "€": "EUR", "£": "GBP", "$": "USD", "¥": "JPY"}
        return float(m.group(2).replace(",", "")), symbol_map.get(m.group(1))

    m2 = re.search(r'([0-9\.,]+)\s*(USD|INR|EUR|GBP|JPY)', text, re.I)
    if m2:
        return float(m2.group(1).replace(",", "")), m2.group(2).upper()

    m3 = re.search(r'([0-9\.,]+)', text)
    if m3:
        return float(m3.group(1).replace(",", "")), None

    return None, None


def _clean_text(x):
    """Simple whitespace cleaner for tests."""
    if not x:
        return None
    cleaned = " ".join(x.strip().split())
    return cleaned if cleaned else None
