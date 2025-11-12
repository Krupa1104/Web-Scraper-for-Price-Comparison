# src/api/compare_api.py
from fastapi import APIRouter, HTTPException, Depends
from ..utils.auth import validate_api_key

router = APIRouter(prefix="/v1", tags=["Compare"])

@router.get("/compare")
def compare_prices(product_id: str, x_api_key: str = Depends(validate_api_key)):
    """Return sample comparison data for a product_id."""
    if not product_id:
        raise HTTPException(status_code=400, detail="product_id is required")

    results = [
        {"source": "Amazon", "price": 999, "timestamp": "2025-11-02T12:00:00Z"},
        {"source": "Flipkart", "price": 950, "timestamp": "2025-11-02T12:01:00Z"}
    ]

    prices = [r["price"] for r in results]

    return {
        "product_id": product_id,
        "results": results,
        "min_price": min(prices),
        "max_price": max(prices),
        "avg_price": sum(prices) / len(prices)
    }
