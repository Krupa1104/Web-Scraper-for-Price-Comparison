# src/models/product_model.py
from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

# Request payload model
class ProductCreate(BaseModel):
    url: HttpUrl
    source: Optional[str] = None


# DB storage model
class ProductDB(BaseModel):
    product_id: str
    url: HttpUrl
    source: Optional[str] = None
    created_at: datetime


# Response model used for OpenAPI /docs example
class ProductResponse(BaseModel):
    productId: str
    status: str
    title: Optional[str] = None
    source: Optional[str] = None


# Optional classic object model if needed
class Product:
    def __init__(self, name, price, sku):
        self.name = name
        self.price = price
        self.sku = sku
