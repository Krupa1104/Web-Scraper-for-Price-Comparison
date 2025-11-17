# src/api/price_history_api.py

from fastapi import APIRouter, Query, HTTPException
from datetime import datetime
from src.db.database import price_history_col

router = APIRouter(prefix="/price-history", tags=["Price History"])


@router.get("/")
def get_price_history(
    product_id: str = Query(..., description="Product ID to fetch price history for"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    sort: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
):
    """
    Returns paginated price history from MongoDB.
    """

    try:
        skip = (page - 1) * limit
        sort_order = -1 if sort == "desc" else 1

        cursor = (
            price_history_col.find({"product_id": product_id})
            .sort("timestamp", sort_order)
            .skip(skip)
            .limit(limit)
        )

        results = []
        for item in cursor:
            results.append({
                "price": float(item.get("price", 0)),
                "timestamp": item.get("timestamp").isoformat()
            })

        if not results:
            raise HTTPException(status_code=404, detail="No price history found")

        return results

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
