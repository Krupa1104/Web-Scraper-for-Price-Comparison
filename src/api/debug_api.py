# src/api/debug_api.py
from fastapi import APIRouter
from src.db.database import db_client

router = APIRouter(tags=["Debug"])

@router.get("/debug/db-products")
def debug_products():
    """Returns exactly what FastAPI is reading from MongoDB."""
    products = list(db_client["products"].find({}))
    
    # Convert ObjectId to string so JSON doesn't break
    for p in products:
        p["_id"] = str(p["_id"])
    return products
