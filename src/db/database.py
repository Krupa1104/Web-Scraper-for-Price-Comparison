# src/db/database.py

from pymongo import MongoClient, errors
from datetime import datetime, timezone
from bson.objectid import ObjectId
import os
import time

# ==========================================================
# ENVIRONMENT DETECTION
# ==========================================================

# GitHub Actions sets CI=true
IS_CI = os.getenv("CI", "").lower() == "true"

# ==========================================================
# 🔥 IF RUNNING IN CI → USE GITHUB MONGO SERVICE
# ==========================================================

if IS_CI:
    print("⚙ CI environment detected → Using GitHub Actions MongoDB")
    MONGO_HOST = "localhost"   # GitHub exposes service on localhost
    MONGO_PORT = 27017

    def get_mongo_client_ci():
        """Retry logic so tests don’t fail if Mongo starts slowly."""
        for _ in range(10):  # retry up to 10 times
            try:
                client = MongoClient(
                    f"mongodb://{MONGO_HOST}:{MONGO_PORT}/",
                    serverSelectionTimeoutMS=2000
                )
                client.server_info()  # triggers actual connection check
                print("✅ Connected to GitHub Actions MongoDB")
                return client
            except Exception:
                print("⏳ Waiting for MongoDB service to be ready...")
                time.sleep(2)

        raise RuntimeError("❌ CI MongoDB failed to start after retries")

    client = get_mongo_client_ci()
    DB_NAME = "test_db"

else:
    # ==========================================================
    # 🔥 PRODUCTION / LOCAL MODE — USE ATLAS FIRST
    # ==========================================================

    ATLAS_URI = os.getenv(
        "ATLAS_URI",
        "mongodb+srv://kruparjkm_db_user:HW03CF7eBmBLBFxt@cluster0.bdbi1ol.mongodb.net/price_compare_db?retryWrites=true&w=majority&appName=Cluster0"
    )
    DB_NAME = "price_compare_db"

    try:
        client = MongoClient(ATLAS_URI, serverSelectionTimeoutMS=5000)
        client.server_info()
        print("✅ Connected to MongoDB Atlas")
    except Exception as atlas_error:
        print("⚠ Atlas connection failed, attempting LOCAL MongoDB...")

        LOCAL_URI = "mongodb://127.0.0.1:27017/"

        try:
            client = MongoClient(LOCAL_URI)
            client.server_info()
            print("✅ Connected to LOCAL MongoDB")
        except Exception as local_error:
            raise RuntimeError(
                f"❌ MongoDB connection failed.\n"
                f"Atlas error: {atlas_error}\n"
                f"Local error: {local_error}"
            )

# ==========================================================
# DATABASE + COLLECTIONS
# ==========================================================

db_client = client[DB_NAME]
products_col = db_client["products"]
price_history_col = db_client["price_history"]

# ==========================================================
# HELPERS
# ==========================================================

def get_db_connection():
    return db_client

# ==========================================================
# PRODUCT OPERATIONS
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
# PRICE HISTORY OPERATIONS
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