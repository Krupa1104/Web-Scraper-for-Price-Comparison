# src/api/register_api.py
from fastapi import FastAPI, HTTPException, Depends
from models.product_model import ProductCreate
from db.database import db
from ..utils.auth import validate_api_key
import uuid

app = FastAPI(title="PriceCompare API - Register")

@app.post("/v1/product", status_code=201)
def register_product(
    payload: ProductCreate,
    x_api_key: str = Depends(validate_api_key)
):
    """Register a product to track by URL. Prevents duplicates by URL."""
    url_str = str(payload.url)

    existing = db.get_by_url(url_str)
    if existing:
        raise HTTPException(status_code=409, detail="Product already registered")

    product_id = "p_" + uuid.uuid4().hex[:12]
    rec = db.insert_product(product_id=product_id, url=url_str, source=payload.source or "")

    return {"productId": rec["product_id"], "status": "registered", "title": None, "source": rec["source"]}
