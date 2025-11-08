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
except errors.ConnectionFailure as e:
    raise RuntimeError(f"❌ Failed to connect to MongoDB: {e}")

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
