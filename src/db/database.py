# src/db/database.py
from typing import Optional
from datetime import datetime, timezone
import threading

_lock = threading.Lock()

class InMemoryDB:
    def __init__(self):
        # Store by URL -> record
        self._by_url = {}

    def get_by_url(self, url: str) -> Optional[dict]:
        return self._by_url.get(url)

    def insert_product(self, product_id: str, url: str, source: str) -> dict:
        with _lock:
            # Use timezone-aware UTC datetime
            now = datetime.now(timezone.utc)
            rec = {
                "product_id": product_id,
                "url": url,
                "source": source,
                "created_at": now
            }
            self._by_url[url] = rec
            return rec

# Single shared DB instance
db = InMemoryDB()
