# src/api/compare_api.py

from fastapi import APIRouter, HTTPException, Query, Depends
from datetime import datetime
from src.scraper.amazon_scraper import scrape_amazon
from src.scraper.flipkart_scraper import scrape_flipkart
from src.db.database import db_client
from src.utils.auth import validate_api_key
from src.utils.rate_limit import rate_limiter
from rapidfuzz import fuzz

router = APIRouter(
    prefix="",
    tags=["Compare API"],
    dependencies=[Depends(validate_api_key), Depends(rate_limiter)]
)


def similar(a, b, threshold=65):
    """Safer fuzzy title matcher with higher accuracy."""
    if not a or not b:
        return False
    return fuzz.partial_ratio(a.lower(), b.lower()) >= threshold


@router.get("/compare")
def compare_prices(
    product_id: str = Query(None, description="DB stored product ID"),
    url: str = Query(None, description="Optional product URL for Swagger testing")
):
    """
    Compare prices across Amazon & Flipkart.
    - Frontend uses ONLY product_id.
    - Swagger may pass product_id + url.
    """

    # Must have at least product_id or url
    if not product_id and not url:
        raise HTTPException(status_code=422, detail="Missing required parameter")

    # 1. Fetch DB record if product_id is used
    record = None
    if product_id:
        record = db_client["products"].find_one({"product_id": product_id})

    product_url = url or (record["url"] if record else None)

    if not product_url:
        raise HTTPException(status_code=404, detail="Product not found in DB")

    # Detect primary source
    is_amazon = "amazon." in product_url
    is_flipkart = "flipkart.com" in product_url

    if not (is_amazon or is_flipkart):
        raise HTTPException(status_code=400, detail="Unsupported URL")

    # 2. SCRAPE PRIMARY SITE (safe wrapper)
    try:
        primary_data = scrape_amazon(product_url) if is_amazon else scrape_flipkart(product_url)
    except Exception as e:
        return {
            "results": [],
            "message": "Primary site scraping failed",
            "generated_at": datetime.utcnow().isoformat()
        }

    if not primary_data or primary_data.get("price") is None:
        return {
            "results": [],
            "message": "Primary site scraping failed",
            "generated_at": datetime.utcnow().isoformat()
        }

    results = [primary_data]
    primary_title = primary_data.get("title", "")

    # 3. Find matching other-site product in DB
    all_products = list(db_client["products"].find({}))
    best_match_url = None
    best_score = 0

    for p in all_products:
        if p["product_id"] == product_id:
            continue

        # Looking for opposite source
        if is_amazon and p["source"] != "flipkart":
            continue
        if is_flipkart and p["source"] != "amazon":
            continue

        try:
            candidate = (
                scrape_flipkart(p["url"]) if is_amazon else scrape_amazon(p["url"])
            )
        except:
            continue

        sec_title = candidate.get("title")
        if not sec_title:
            continue

        score = fuzz.partial_ratio(primary_title.lower(), sec_title.lower())

        if score > best_score:
            best_score = score
            best_match_url = p["url"]

    # 4. No secondary found → return single result
    if not best_match_url:
        price_val = primary_data["price"]
        return {
            "results": results,
            "min_price": price_val,
            "max_price": price_val,
            "avg_price": price_val,
            "cheapest_source": results[0]["source"],
            "generated_at": datetime.utcnow().isoformat()
        }

    # 5. SCRAPE SECONDARY SITE
    try:
        secondary_data = (
            scrape_flipkart(best_match_url) if is_amazon else scrape_amazon(best_match_url)
        )
    except:
        secondary_data = None

    if (
        secondary_data
        and secondary_data.get("price") is not None
        and similar(primary_title, secondary_data.get("title"))
    ):
        results.append(secondary_data)

    prices = [r["price"] for r in results]

    return {
        "results": results,
        "min_price": min(prices),
        "max_price": max(prices),
        "avg_price": round(sum(prices) / len(prices), 2),
        "cheapest_source": min(results, key=lambda x: x["price"])["source"],
        "generated_at": datetime.utcnow().isoformat()
    }
