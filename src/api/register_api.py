
# src/api/register_api.py
from fastapi import FastAPI, HTTPException
from models.product_model import ProductCreate
from db.database import db
import uuid

from fastapi import FastAPI, HTTPException
from models.product_model import ProductCreate, ProductDB
from db.database import db
import uuid
from datetime import datetime


app = FastAPI(title="PriceCompare API - Register")

@app.post("/v1/product", status_code=201)
def register_product(payload: ProductCreate):
    """

    Register a product to track by URL.
    Prevents duplicates by URL.
=======
    Register a product to track by URL (or SKU in future).
    Validates URL via pydantic HttpUrl. Prevents duplicates (by URL).
>>>>>>> origin/main
    Returns productId and status.
    """
    url_str = str(payload.url)

    # Duplication check
    existing = db.get_by_url(url_str)
    if existing:
        raise HTTPException(status_code=409, detail="Product already registered")


    # Generate unique ID

    # Generate ID

    product_id = "p_" + uuid.uuid4().hex[:12]
    rec = db.insert_product(product_id=product_id, url=url_str, source=payload.source or "")

    return {"productId": rec["product_id"], "status": "registered", "title": None, "source": rec["source"]}
