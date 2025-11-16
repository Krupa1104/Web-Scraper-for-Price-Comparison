# src/scraper/dynamic_scraper.py
import asyncio
import requests
from playwright.async_api import async_playwright

class DynamicScraperError(Exception):
    pass


async def _fetch_with_playwright(url: str, timeout: int = 20000) -> str:
    """
    Try loading the page fully with Playwright.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        try:
            await page.goto(url, timeout=timeout, wait_until="networkidle")
            html = await page.content()
        except Exception as e:
            raise DynamicScraperError(f"Playwright error: {e}")
        finally:
            await browser.close()

    return html


def fetch_dynamic_page(url: str, timeout: int = 10) -> str:
    """
    Main wrapper:
    1. Try Playwright
    2. If Playwright fails → fallback to requests
    3. If BOTH fail → raise DynamicScraperError
    """
    # 1. TRY PLAYWRIGHT
    try:
        return asyncio.run(_fetch_with_playwright(url, timeout * 1000))
    except Exception as e:
        print(f"[WARN] Playwright failed → fallback: {e}")

    # 2. FALLBACK: REQUESTS
    try:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()

        if "<html" not in resp.text.lower():
            raise Exception("Invalid HTML")

        return resp.text
    except Exception as e:
        raise DynamicScraperError(f"Both Playwright and requests failed: {e}")
