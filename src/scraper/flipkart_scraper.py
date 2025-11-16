# src/scraper/flipkart_scraper.py
"""
Flipkart scraper — updated for 2025 page layouts.
Extracts product title, price, and seller.
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
from src.scraper.dynamic_scraper import fetch_dynamic_page, DynamicScraperError


class ScraperError(Exception):
    """Custom exception for scraper errors."""
    pass


def fetch_page(url: str) -> str:
    """Fetch HTML content for a given Flipkart product URL (with dynamic fallback)."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        )
    }
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 404:
            raise ScraperError("Product not found (404).")
        elif resp.status_code >= 400:
            raise ScraperError(f"HTTP {resp.status_code}: Failed to fetch product page.")
        if len(resp.text) < 20000:
            # Flipkart pages are heavy; <20k usually means partially loaded page
            html = fetch_dynamic_page(url)
            return html
        return resp.text
    except Exception as e:
        raise ScraperError(f"Failed to fetch Flipkart page: {e}")


def parse_flipkart_page(html: str) -> dict:
    """Parse Flipkart HTML and extract product info."""
    soup = BeautifulSoup(html, "html.parser")

    # Title
    title = soup.find("span", {"class": "B_NuCI"}) or soup.find("h1")
    title_text = title.get_text(strip=True) if title else None

    # Price (2025 layouts sometimes use <div> or <span>)
    price = (
        soup.find("div", {"class": "_30jeq3 _16Jk6d"})
        or soup.find("div", {"class": "Nx9bqj CxhGGd"})
        or soup.find("span", {"class": "Uo8X3b"})
        or soup.find("div", {"class": "_25b18c"})
    )
    price_text = price.get_text(strip=True) if price else None

    # Seller
    seller = (
        soup.find("div", {"class": "_1RLviY"})
        or soup.find("div", {"class": "_3CWtsA"})
        or soup.find("a", {"class": "_1fQZEK"})
        or soup.find("span", {"class": "_2Kn22P gBNbID"})
    )
    seller_text = seller.get_text(strip=True) if seller else "Flipkart Seller"

    if not title_text or not price_text:
        raise ScraperError("Unable to locate product title or price on Flipkart page.")

    # Clean up price
    clean_price = float(
        price_text.replace("₹", "").replace(",", "").strip()
        .split(" ")[0].replace("-", "").replace("\xa0", "")
    )

    return {
        "title": title_text,
        "price": clean_price,
        "currency": "INR",
        "seller": seller_text,
        "source": "flipkart",
        "timestamp": datetime.utcnow().isoformat()
    }


def scrape_flipkart(url: str) -> dict:
    """Main entrypoint for Flipkart scraper."""
    if "flipkart.com" not in url:
        raise ScraperError("Invalid Flipkart URL.")

    try:
        html = fetch_page(url)
        data = parse_flipkart_page(html)
        print(f"[INFO] ✅ Fetched Flipkart price for {data['title']} — ₹{data['price']}")
        return data
    except Exception as e:
        print(f"[ERROR] Flipkart scraper failed: {e}")
        return {"source": "flipkart", "price": None, "error": str(e), "timestamp": datetime.utcnow().isoformat()}

