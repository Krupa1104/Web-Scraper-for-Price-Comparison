# src/api/price_history_api.py
from fastapi import APIRouter, Query, HTTPException
from datetime import datetime
from typing import List, Optional
from src.db.database import get_db_connection

router = APIRouter(prefix="/price-history", tags=["Price History"])

@router.get("/")
def get_price_history(
    product_id: int = Query(..., description="Product ID to fetch price history for"),
    page: int = Query(1, ge=1, description="Page number for pagination"),
    limit: int = Query(10, ge=1, le=100, description="Number of records per page"),
    sort: str = Query("desc", pattern="^(asc|desc)$", description="Sort order by timestamp"),

):
    """
    Returns a paginated and sorted price history for a given product.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        offset = (page - 1) * limit
        order_clause = "ASC" if sort.lower() == "asc" else "DESC"

        query = f"""
            SELECT price, timestamp
            FROM history
            WHERE product_id = %s
            ORDER BY timestamp {order_clause}
            LIMIT %s OFFSET %s
        """

        cursor.execute(query, (product_id, limit, offset))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            raise HTTPException(status_code=404, detail="No price history found for this product")

        return rows

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))