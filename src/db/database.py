# src/db/database.py

from pymongo import MongoClient
from datetime import datetime, timezone
from bson.objectid import ObjectId
import os

DB_NAME = "price_compare_db"

# ==========================================================
# SAFE LAZY CLIENT INITIALIZATION (CI-FRIENDLY)
# ==========================================================

_client = None  # Global cached client


def get_client():
    """Return global MongoDB client, initialize only when first used."""
    global _client
    if _client is not None:
        return _client

    # Detect CI (GitHub Actions)
    if os.getenv("GITHUB_ACTIONS") == "true":
        mongo_uri = "mongodb://localhost:27017"
        _client = MongoClient(mongo_uri, serverSelectionTimeoutMS=2000)
        return _client

    # Local MongoDB (developer machine)
    atlas_uri = os.getenv(
        "ATLAS_URI",
        "mongodb+srv://kruparjkm_db_user:HW03CF7eBmBLBFxt@cluster0.bdbi1ol.mongodb.net"
    )
    _client = MongoClient(atlas_uri, serverSelectionTimeoutMS=5000)
    return _client


def get_db_connection():
    return get_client()[DB_NAME]


# ==========================================================
# COLLECTION HANDLES (resolved only when used)
# ==========================================================

def products():
    return get_db_connection()["products"]

def price_history():
    return get_db_connection()["price_history"]


# ==========================================================
# PRODUCT OPERATIONS
# ==========================================================

def get_by_url(url: str):
    return products().find_one({"url": url})


def insert_product(product_id: str, url: str, source: str, title: str = None):
    record = {
        "_id": ObjectId(),
        "product_id": product_id,
        "url": url,
        "source": source,
        "created_at": datetime.now(timezone.utc),
        "title": title
    }
    products().insert_one(record)
    return record


def get_product(product_id: str):
    return products().find_one({"product_id": product_id})


def get_all_products():
    return list(products().find())


# ==========================================================
# PRICE HISTORY OPERATIONS
# ==========================================================

def insert_price_history(product_id: str, price: float):
    record = {
        "_id": ObjectId(),
        "product_id": product_id,
        "price": price,
        "timestamp": datetime.now(timezone.utc)
    }
    price_history().insert_one(record)
    return record


def get_price_history(product_id: str, sort="desc", limit=10, offset=0):
    order = -1 if sort == "desc" else 1
    return (
        price_history()
        .find({"product_id": product_id})
        .sort("timestamp", order)
        .skip(offset)
        .limit(limit)
    )
