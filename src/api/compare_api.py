from fastapi import APIRouter, HTTPException, Query
from datetime import datetime
from src.scraper.amazon_scraper import scrape_amazon
from src.scraper.flipkart_scraper import scrape_flipkart
from src.db.database import db_client
from src.normalizer import convert_currency, normalize_units, remove_duplicates

router = APIRouter(prefix="/v1", tags=["Compare API"])

@router.get("/compare")
def compare_prices(
    product_id: str = Query(None, description="Product ID (registered)"),
    url: str = Query(None, description="Optional direct product URL"),
):
    # Existing logic for URL resolution and scraping
    product_url = None
    if product_id:
        record = db_client["products"].find_one({"product_id": product_id})
        if record:
            product_url = record["url"]
    if url:
        product_url = url
    if not product_url:
        raise HTTPException(status_code=400, detail="Provide a valid product_id or URL.")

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

    results = [
        {
            "source": base_site,
            "price": base_data["price"],  # Keep raw price initially
            "title": base_data.get("title"),
            "timestamp": datetime.utcnow().isoformat()
        }
    ]

    other_site = "flipkart" if base_site == "amazon" else "amazon"
    other_record = db_client["products"].find_one({"source": other_site})

    if other_record:
        try:
            if other_site == "amazon":
                other_data = scrape_amazon(other_record["url"])
            else:
                other_data = scrape_flipkart(other_record["url"])

            if other_data and other_data.get("price"):
                results.append({
                    "source": other_site,
                    "price": other_data["price"],
                    "title": other_data.get("title"),
                    "timestamp": datetime.utcnow().isoformat()
                })
        except Exception as e:
            print(f"[ERROR] Failed to scrape {other_site}: {e}")

    # --- Normalize prices and units before calculations ---
    for prod in results:
        prod['price'] = convert_currency(str(prod.get('price', '')), to_currency='USD')
        # If you have units (e.g., weight), normalize here, for example:
        # if 'weight' in prod:
        #     prod['weight'] = normalize_units(prod['weight'])

    # Deduplicate results just in case (will not harm even few items)
    unique_results = remove_duplicates(results)

    valid_prices = [float(r["price"].replace('$', '')) for r in unique_results if r["price"]]
    if not valid_prices:
        raise HTTPException(status_code=500, detail="No valid prices fetched from scrapers.")

    min_price = min(valid_prices)
    max_price = max(valid_prices)
    avg_price = round(sum(valid_prices) / len(valid_prices), 2)
    cheapest_source = min(
        (r for r in unique_results if r["price"]),
        key=lambda r: float(r["price"].replace('$', ''))
    )["source"]

    response = {
        "results": unique_results,
        "min_price": min_price,
        "max_price": max_price,
        "avg_price": avg_price,
        "cheapest_source": cheapest_source,
        "generated_at": datetime.utcnow().isoformat(),
    }

    return response