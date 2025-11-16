# src/db/database.py
from pymongo import MongoClient
from datetime import datetime, timezone
from bson.objectid import ObjectId

# ABSOLUTELY FIXED connection
MONGO_URI = "mongodb://127.0.0.1:27017/"
DB_NAME = "price_compare_db"

client = MongoClient(MONGO_URI)
db_client = client[DB_NAME]

products_col = db_client["products"]
price_history_col = db_client["price_history"]

def get_db_connection():
    return db_client

def get_by_url(url: str):
    return products_col.find_one({"url": url})

def insert_product(product_id: str, url: str, source: str):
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
    return products_col.find_one({"product_id": product_id})

def get_all_products():
    return list(products_col.find())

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
