# Lightweight in-memory DB adapter for development/testing.
# Swap this for a real DB (Postgres) later.
from typing import Optional
from datetime import datetime
import threading

_lock = threading.Lock()

class InMemoryDB:
    def __init__(self):
        # store by URL -> record
        self._by_url = {}

    def get_by_url(self, url: str) -> Optional[dict]:
        return self._by_url.get(url)

    def insert_product(self, product_id: str, url: str, source: str) -> dict:
        with _lock:
            now = datetime.utcnow()
            rec = {
                "product_id": product_id,
                "url": url,
                "source": source,
                "created_at": now
            }
            self._by_url[url] = rec
            return rec

# Single DB instance for this module
db = InMemoryDB()
