# src/db/database.py
from pymongo import MongoClient, errors
from datetime import datetime, timezone
from bson.objectid import ObjectId

# MongoDB connection (local)
MONGO_URI = "mongodb://localhost:27017/"

try:
    client = MongoClient(MONGO_URI)
    db_client = client["price_compare_db"]
    products_col = db_client["products"]
    price_history_col = db_client["price_history"]
except errors.ConnectionFailure as e:
    raise RuntimeError(f"❌ Failed to connect to MongoDB: {e}")


# -----------------------------
# ✅ DB Connection Helper
# -----------------------------
def get_db_connection():
    """
    Return a database client reference for other modules to use.
    This keeps backward compatibility with existing imports.
    """
    return db_client


# -----------------------------
# Product-related operations
# -----------------------------
def get_by_url(url: str):
    """Check if a product with this URL already exists."""
    return products_col.find_one({"url": url})


def insert_product(product_id: str, url: str, source: str):
    """Insert a new product record into MongoDB."""
    now = datetime.now(timezone.utc)
    record = {
        "_id": ObjectId(),
        "product_id": product_id,
        "url": url,
        "source": source,
        "created_at": now
    }
    products_col.insert_one(record)
    return record


def get_product(product_id: str):
    """Fetch a product by its ID."""
    return products_col.find_one({"product_id": product_id})


def get_all_products():
    """List all products (for debugging)."""
    return list(products_col.find())


# -----------------------------
# Price History-related operations (Optional, for /price-history)
# -----------------------------
def insert_price_history(product_id: str, price: float):
    """Insert a new price entry for a product."""
    now = datetime.now(timezone.utc)
    record = {
        "_id": ObjectId(),
        "product_id": product_id,
        "price": price,
        "timestamp": now
    }
    price_history_col.insert_one(record)
    return record


def get_price_history(product_id: str, sort: str = "desc", limit: int = 10, offset: int = 0):
    """Fetch price history for a given product with sorting and pagination."""
    sort_order = -1 if sort == "desc" else 1
    cursor = (
        price_history_col.find({"product_id": product_id})
        .sort("timestamp", sort_order)
        .skip(offset)
        .limit(limit)
    )
    return list(cursor)