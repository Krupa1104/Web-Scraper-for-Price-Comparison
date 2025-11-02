# src/amazon_scraper.py
"""
Amazon scraper module.
Public API:
    - scrape_amazon(url, use_playwright=False, timeout=5.0)
Returns dict: { "title": str|None, "price": float|None, "currency": str|None, "seller": str|None }
Handles missing price gracefully (returns None for price/currency).
"""

import re
import time
from typing import Optional, Dict

import requests
from bs4 import BeautifulSoup

# Optional import for dynamic pages
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
    PLAYWRIGHT_AVAILABLE = True
except Exception:
    PLAYWRIGHT_AVAILABLE = False

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

PRICE_ID_CANDIDATES = [
    "priceblock_ourprice",
    "priceblock_dealprice",
    "priceblock_saleprice",
]

# ----------------------------
# Utility functions
# ----------------------------
def _clean_text(x: Optional[str]) -> Optional[str]:
    if not x:
        return None
    cleaned = " ".join(x.strip().split())
    return cleaned if cleaned else None

def _extract_price_and_currency_from_text(text: Optional[str]):
    if not text:
        return None, None
    text = text.strip()
    m = re.search(r'([₹€£$¥]|USD|INR|EUR|GBP|JPY)\s*([0-9\.,]+)', text, re.IGNORECASE)
    if m:
        symbol_map = {"₹": "INR", "€": "EUR", "£": "GBP", "$": "USD", "¥": "JPY"}
        currency = symbol_map.get(m.group(1), m.group(1).upper())
        price = float(m.group(2).replace(",", "").replace(" ", ""))
        return price, currency
    m2 = re.search(r'([0-9\.,]+)\s*(USD|INR|EUR|GBP|JPY)', text, re.IGNORECASE)
    if m2:
        price = float(m2.group(1).replace(",", ""))
        return price, m2.group(2).upper()
    m3 = re.search(r'([0-9\.,]+)', text)
    if m3:
        price = float(m3.group(1).replace(",", ""))
        return price, None
    return None, None

def _parse_with_bs4(html: str) -> Dict[str, Optional[str]]:
    soup = BeautifulSoup(html, "lxml")
    title_tag = soup.find(id="productTitle")
    title = _clean_text(title_tag.get_text()) if title_tag else None

    # Extract price text
    price_text = None
    for pid in PRICE_ID_CANDIDATES:
        el = soup.find(id=pid)
        if el and el.get_text(strip=True):
            price_text = el.get_text(" ", strip=True)
            break
    if not price_text:
        meta_price = soup.find("span", {"data-a-color": "price"})
        if meta_price and meta_price.get_text(strip=True):
            price_text = meta_price.get_text(" ", strip=True)

    # Extract seller
    seller = None
    seller_el = soup.find(id="sellerProfileTriggerId")
    if seller_el:
        seller = _clean_text(seller_el.get_text())
    if not seller:
        byline = soup.find(id="bylineInfo")
        if byline:
            seller = _clean_text(byline.get_text())
    if not seller:
        merchant = soup.find(id="merchant-info")
        if merchant:
            seller = _clean_text(merchant.get_text())

    return {"title": title, "raw_price_text": price_text, "seller": seller}

# ----------------------------
# Scraping methods
# ----------------------------
def _scrape_via_requests(url: str, timeout: float = 5.0) -> Dict[str, Optional[str]]:
    resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    resp.raise_for_status()
    return _parse_with_bs4(resp.text)

def _scrape_via_playwright(url: str, timeout: float = 5.0) -> Dict[str, Optional[str]]:
    if not PLAYWRIGHT_AVAILABLE:
        raise RuntimeError("Playwright not available. Install with `pip install playwright` and `playwright install`")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(java_script_enabled=True)
        page = context.new_page()
        page.set_default_navigation_timeout(int(timeout * 1000))
        page.goto(url, wait_until="domcontentloaded")
        html = page.content()
        browser.close()
    return _parse_with_bs4(html)

# ----------------------------
# Public API
# ----------------------------
def scrape_amazon(url: str, use_playwright: bool = False, timeout: float = 5.0) -> dict:
    """
    Public API to scrape Amazon product page.
    Returns dict: { "title", "price", "currency", "seller", "elapsed_seconds" }
    """
    import time
    start = time.time()
    parsed = None

    try_paths = []
    if use_playwright:
        if PLAYWRIGHT_AVAILABLE:
            try_paths.append("_playwright")
        try_paths.append("_requests")  # fallback to requests if playwright unavailable
    else:
        try_paths.append("_requests")
        if PLAYWRIGHT_AVAILABLE:
            try_paths.append("_playwright")

    for path in try_paths:
        try:
            if path == "_requests":
                parsed = _scrape_via_requests(url, timeout=timeout)
            elif path == "_playwright":
                parsed = _scrape_via_playwright(url, timeout=timeout)
            break
        except Exception:
            parsed = None

    if parsed is None:
        return {"title": None, "price": None, "currency": None, "seller": None, "elapsed_seconds": 0.0}

    price, currency = _extract_price_and_currency_from_text(parsed.get("raw_price_text") or "")
    elapsed = time.time() - start
    return {
        "title": parsed.get("title"),
        "price": price,
        "currency": currency,
        "seller": parsed.get("seller"),
        "elapsed_seconds": round(elapsed, 3),
    }


# Public helper for testing HTML parsing directly
def extract_product_info(html: Optional[str]) -> dict:
    if html is None:
        return {"title": None, "price": None, "currency": None, "seller": None}
    parsed = _parse_with_bs4(html)
    price, currency = _extract_price_and_currency_from_text(parsed.get("raw_price_text") or "")
    return {
        "title": parsed.get("title"),
        "price": price,
        "currency": currency,
        "seller": parsed.get("seller"),
    }
