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

# -----------------------------
# Fuzzy title matcher
# -----------------------------
def similar(a, b, threshold=55):
    if not a or not b:
        return False
    return fuzz.partial_ratio(a.lower(), b.lower()) >= threshold


# -----------------------------
# Compare endpoint
# -----------------------------
@router.get("/compare")
def compare_prices(
    product_id: str = Query(None, description="DB product ID"),
    url: str = Query(None, description="Product URL")
):
    if not product_id or not url:
        raise HTTPException(status_code=422, detail="Missing required parameter")

    record = db_client["products"].find_one({"product_id": product_id})
    if not record:
        raise HTTPException(status_code=404, detail="Product not found in DB")

    product_url = url
    is_amazon = "amazon." in product_url
    is_flipkart = "flipkart.com" in product_url

    if not is_amazon and not is_flipkart:
        raise HTTPException(status_code=400, detail="Unsupported URL")

    results = []

    # ⭐ SCRAPE PRIMARY SITE
    primary_data = scrape_amazon(product_url) if is_amazon else scrape_flipkart(product_url)
    if not primary_data.get("price"):
        return {
            "results": [],
            "message": "Primary site scraping failed",
            "generated_at": datetime.utcnow().isoformat()
        }

    results.append(primary_data)
    primary_title = primary_data.get("title")

    # -----------------------------
    # ⭐ FIND BEST MATCH IN DB USING FUZZY TITLE MATCHING
    # -----------------------------
    all_products = list(db_client["products"].find({}))
    best_match_url = None
    best_score = 0

    for p in all_products:
        if p["product_id"] == product_id:
            continue

        # Opposite source
        if is_amazon and p["source"] != "flipkart":
            continue
        if is_flipkart and p["source"] != "amazon":
            continue

        # Scrape candidate title
        try:
            candidate = (
                scrape_flipkart(p["url"]) if is_amazon else scrape_amazon(p["url"])
            )
            sec_title = candidate.get("title")
        except:
            continue

        if not sec_title:
            continue

        score = fuzz.partial_ratio(primary_title.lower(), sec_title.lower())

        if score > best_score:
            best_score = score
            best_match_url = p["url"]

    # -----------------------------
    # ⭐ IF NO MATCH FOUND → return only primary
    # -----------------------------
    if not best_match_url:
        return {
            "results": results,
            "min_price": results[0]["price"],
            "max_price": results[0]["price"],
            "avg_price": results[0]["price"],
            "cheapest_source": results[0]["source"],
            "generated_at": datetime.utcnow().isoformat()
        }

    # -----------------------------
    # ⭐ SCRAPE SECONDARY SITE NOW
    # -----------------------------
    secondary_data = (
        scrape_flipkart(best_match_url) if is_amazon else scrape_amazon(best_match_url)
    )

    if secondary_data.get("price") and similar(primary_title, secondary_data.get("title")):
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
