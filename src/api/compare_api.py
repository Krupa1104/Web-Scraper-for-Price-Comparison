# src/api/compare_api.py
from fastapi import APIRouter, HTTPException, Query, Depends
from datetime import datetime
from src.scraper.amazon_scraper import scrape_amazon
from src.scraper.flipkart_scraper import scrape_flipkart
from src.db.database import db_client

# Auth + rate limit
from src.utils.auth import validate_api_key
from src.utils.rate_limit import rate_limiter

router = APIRouter(
    prefix="",
    tags=["Compare API"],
    dependencies=[Depends(validate_api_key), Depends(rate_limiter)]
)

@router.get("/compare")
def compare_prices(
    product_id: str = Query(None, description="Product ID (registered)"),
    url: str = Query(None, description="Optional direct URL")
):
    product_url = None

    # DB lookup if product_id provided
    if product_id:
        record = db_client["products"].find_one({"product_id": product_id})
        if record:
            product_url = record["url"]

    # URL overrides DB
    if url:
        product_url = url

    if not product_url:
        raise HTTPException(status_code=400, detail="Provide a valid product_id or URL.")

    # Scrape based on domain
    if "amazon." in product_url:
        base_site = "amazon"
        base_data = scrape_amazon(product_url)
    elif "flipkart.com" in product_url:
        base_site = "flipkart"
        base_data = scrape_flipkart(product_url)
    else:
        raise HTTPException(status_code=400, detail="Unsupported URL domain.")

    if not base_data or not base_data.get("price"):
        raise HTTPException(status_code=500, detail=f"Failed to scrape {base_site} product page.")

    results = [{
        "source": base_site,
        "price": float(base_data["price"]),
        "title": base_data.get("title"),
        "timestamp": datetime.utcnow().isoformat()
    }]

    valid_prices = [r["price"] for r in results if r["price"]]

    return {
        "results": results,
        "min_price": min(valid_prices),
        "max_price": max(valid_prices),
        "avg_price": round(sum(valid_prices) / len(valid_prices), 2),
        "cheapest_source": base_site,
        "generated_at": datetime.utcnow().isoformat(),
    }
