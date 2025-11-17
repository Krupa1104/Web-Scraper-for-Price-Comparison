# src/db/database.py

from pymongo import MongoClient, errors
from datetime import datetime, timezone
from bson.objectid import ObjectId
import os

# ==========================================================
# DATABASE CONNECTION (COVERAGE-FRIENDLY)
# ==========================================================

try:
    TESTING = os.getenv("TESTING") == "true"
    URI = "mongodb://localhost:27017/" if TESTING else os.getenv(
        "ATLAS_URI",
        "mongodb+srv://kruparjkm_db_user:HW03CF7eBmBLBFxt@cluster0.bdbi1ol.mongodb.net/price_compare_db?retryWrites=true&w=majority&appName=Cluster0"
    )
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    client.server_info()
except Exception as atlas_error:
    try:
        # Local fallback
        client = MongoClient("mongodb://127.0.0.1:27017/")
        client.server_info()
    except Exception as local_err:
        raise RuntimeError(
            f"❌ Cannot connect to MongoDB.\nAtlas error: {atlas_error}\nLocal error: {local_err}"
        )

# ==========================================================
# DATABASE + COLLECTIONS
# ==========================================================

db_client = client["price_compare_db"]
products_col = db_client["products"]
price_history_col = db_client["price_history"]

# ==========================================================
# HELPERS
# ==========================================================

def get_db_connection():
    """Return DB reference."""
    return db_client

# ==========================================================
# PRODUCT OPERATIONS
# ==========================================================

def get_by_url(url: str):
    """Return product by URL (prevents duplicates)."""
    if not url:
        return None
    return products_col.find_one({"url": url})

def insert_product(product_id: str, url: str, source: str, title: str = None):
    """Insert a new product record."""
    now = datetime.now(timezone.utc)
    record = {
        "_id": ObjectId(),
        "product_id": product_id,
        "url": url,
        "source": source,
        "created_at": now,
        "title": title or "",
    }
    products_col.insert_one(record)
    return record

def get_product(product_id: str):
    """Fetch single product."""
    if not product_id:
        return None
    return products_col.find_one({"product_id": product_id})

def get_all_products():
    """Fetch all products."""
    return list(products_col.find())  # convert to list to cover iteration

# ==========================================================
# PRICE HISTORY OPERATIONS
# ==========================================================

def insert_price_history(product_id: str, price: float):
    """Insert price history entry for a product."""
    if price is None:
        price = 0.0
    now = datetime.now(timezone.utc)
    record = {
        "_id": ObjectId(),
        "product_id": product_id,
        "price": price,
        "timestamp": now
    }
    price_history_col.insert_one(record)
    return record

def get_price_history(product_id: str, sort="desc", limit=10, offset=0):
    """Get price history for a product (paginated)."""
    if not product_id:
        return []
    sort_order = -1 if sort == "desc" else 1
    cursor = (
        price_history_col.find({"product_id": product_id})
        .sort("timestamp", sort_order)
        .skip(offset)
        .limit(limit)
    )
    return list(cursor)  # ensure iteration is counted

