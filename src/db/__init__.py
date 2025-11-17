import os
from pymongo import MongoClient
import mongomock

TESTING = os.getenv("TESTING", "false").lower() == "true"

if TESTING:
    client = mongomock.MongoClient()
else:
    MONGO_URL = os.getenv("MONGO_URL")
    client = MongoClient(MONGO_URL)

database = client["price_db"]
products_col = database["products"]
