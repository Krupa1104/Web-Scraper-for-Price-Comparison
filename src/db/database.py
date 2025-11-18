from pymongo import MongoClient
from datetime import datetime, timezone
from bson.objectid import ObjectId
import os

# ==========================================================
# Detect TESTING / CI mode
# ==========================================================
IS_TESTING = os.getenv("TESTING") == "true"

DB_NAME = "price_compare_db"

if IS_TESTING:
    # Use local MongoDB (GitHub Actions service OR your local MongoDB)
    print("🔧 TESTING mode: Using local MongoDB at mongodb://localhost:27017")
    client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=5000)
else:
    # Try Atlas first, fallback to local
    ATLAS_URI = os.getenv(
        "ATLAS_URI",
        "mongodb+srv://kruparjkm_db_user:HW03CF7eBmBLBFxt@cluster0.bdbi1ol.mongodb.net/price_compare_db?retryWrites=true&w=majority"
    )
    try:
        client = MongoClient(ATLAS_URI, serverSelectionTimeoutMS=5000)
        client.server_info()
        print("Connected to MongoDB Atlas")
    except Exception as atlas_error:
        print("⚠ Atlas failed, using LOCAL MongoDB")
        try:
            client = MongoClient("mongodb://127.0.0.1:27017/", serverSelectionTimeoutMS=5000)
            client.server_info()
            print("Connected to LOCAL MongoDB")
        except Exception as local_err:
            raise RuntimeError(
                f"❌ Could not connect to any MongoDB.\nAtlas: {atlas_error}\nLocal: {local_err}"
            )

# ==========================================================
# Collections
# ==========================================================
db_client = client[DB_NAME]
products_col = db_client["products"]
price_history_col = db_client["price_history"]

# ==========================================================
# Helpers
# ==========================================================
def get_db_connection():
    return db_client

# ==========================================================
# Product operations
# ==========================================================
def get_by_url(url: str):
    return products_col.find_one({"url": url})

def insert_product(product_id: str, url: str, source: str, title: str = None):
    now = datetime.now(timezone.utc)
    record = {
        "_id": ObjectId(),
        "product_id": product_id,
        "url": url,
        "source": source,
        "created_at": now,
        "title": title
    }
    products_col.insert_one(record)
    return record

def get_product(product_id: str):
    return products_col.find_one({"product_id": product_id})

def get_all_products():
    return list(products_col.find())

# ==========================================================
# Price History
# ==========================================================
def insert_price_history(product_id: str, price: float):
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
    sort_order = -1 if sort == "desc" else 1
    return (
        price_history_col.find({"product_id": product_id})
        .sort("timestamp", sort_order)
        .skip(offset)
        .limit(limit)
    )
