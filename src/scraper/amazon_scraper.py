# src/scraper/amazon_scraper.py
"""
Amazon Scraper – updated for 2025 layouts.
Extracts title, price, currency, and seller.
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
from src.scraper.dynamic_scraper import fetch_dynamic_page, DynamicScraperError

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch_page(url: str) -> str:
    """Fetch page HTML with dynamic fallback."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code == 404:
            raise Exception("Product not found (404)")
        if len(resp.text) < 20000:
            html = fetch_dynamic_page(url, timeout=25)
            return html
        return resp.text
    except Exception as e:
        print(f"[WARN] Fallback to Playwright for Amazon ({e})")
        return fetch_dynamic_page(url)


def parse_amazon_page(html: str) -> dict:
    """Parse Amazon HTML to extract title, price, seller."""
    soup = BeautifulSoup(html, "html.parser")

    # Title
    title = soup.find(id="productTitle") or soup.find("span", {"id": "title"})
    title_text = title.get_text(strip=True) if title else None

    # Price (updated selectors)
    price = (
        soup.find("span", {"class": "a-price-whole"})
        or soup.find("span", {"class": "a-offscreen"})
        or soup.find(id="priceblock_ourprice")
        or soup.find(id="priceblock_dealprice")
        or soup.find("span", {"data-a-color": "price"})
    )
    price_text = price.get_text(strip=True) if price else None

    # Seller
    seller = (
        soup.find(id="sellerProfileTriggerId")
        or soup.find(id="bylineInfo")
        or soup.find("a", {"id": "seller-link"})
    )
    seller_text = seller.get_text(strip=True) if seller else "Amazon Seller"

    if not title_text or not price_text:
        raise Exception("Unable to extract Amazon product details.")

    clean_price = float(
        price_text.replace("₹", "").replace(",", "").replace("$", "").strip().split(" ")[0]
    )

    return {
        "title": title_text,
        "price": clean_price,
        "currency": "INR",
        "seller": seller_text,
        "source": "amazon",
        "timestamp": datetime.utcnow().isoformat()
    }


def scrape_amazon(url: str) -> dict:
    """Main scraper for Amazon product page."""
    if "amazon." not in url:
        raise Exception("Invalid Amazon URL.")

    try:
        html = fetch_page(url)
        data = parse_amazon_page(html)
        print(f"[INFO] ✅ Amazon price for {data['title']} — ₹{data['price']}")
        return data
    except Exception as e:
        print(f"[ERROR] Amazon scraper failed: {e}")
        return {"source": "amazon", "price": None, "error": str(e), "timestamp": datetime.utcnow().isoformat()}
