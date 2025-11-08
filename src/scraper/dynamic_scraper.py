# src/scraper/dynamic_scraper.py
"""
Dynamic Scraper using Playwright.
Ensures the page is fully rendered before returning HTML.
"""

import asyncio
from playwright.async_api import async_playwright
import requests


class DynamicScraperError(Exception):
    """Raised when dynamic scraping fails."""
    pass


async def _fetch_with_playwright(url: str, timeout: int = 20000) -> str:
    """
    Fetch fully rendered HTML using Playwright (Chromium).
    Waits for price-related elements before returning HTML.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        try:
            print(f"[INFO] 🌐 Loading page in headless browser: {url}")
            await page.goto(url, timeout=timeout, wait_until="networkidle")

            # Wait for typical price-related elements
            for selector in ["span.pdp-price", "div.cp-price", "span.amount", "[data-test='pdp-price']"]:
                try:
                    await page.wait_for_selector(selector, timeout=5000)
                    break
                except Exception:
                    continue

            html = await page.content()
            print("[INFO] ✅ Fully rendered page fetched.")
        except Exception as e:
            raise DynamicScraperError(f"Playwright error: {e}")
        finally:
            await browser.close()
    return html


def fetch_dynamic_page(url: str, timeout: int = 10) -> str:
    """
    Wrapper: tries Playwright first, then falls back to requests.
    """
    try:
        return asyncio.run(_fetch_with_playwright(url, timeout * 1000))
    except Exception as e:
        print(f"[WARN] ⚠️ Playwright failed ({e}); falling back to requests.")
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                              "AppleWebKit/537.36 (KHTML, like Gecko) "
                              "Chrome/120.0 Safari/537.36"
            }
            resp = requests.get(url, headers=headers, timeout=timeout)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as re:
            raise DynamicScraperError(f"Both Playwright and requests failed: {re}")
