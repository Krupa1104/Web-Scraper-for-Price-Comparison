from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

class ProductCreate(BaseModel):
    url: HttpUrl
    source: Optional[str] = None

class ProductDB(BaseModel):
    product_id: str
    url: HttpUrl
    source: Optional[str] = None
    created_at: datetime
