# src/utils/rate_limit.py
from fastapi import HTTPException, Header, Request
from datetime import datetime, timedelta

RATE_LIMIT = {}
WINDOW = timedelta(minutes=1)
MAX_REQUESTS = 10

def rate_limiter(request: Request, x_api_key: str = Header(None)):
    # For missing API key → this is validated separately
    if x_api_key is None:
        return

    now = datetime.utcnow()

    if x_api_key not in RATE_LIMIT:
        RATE_LIMIT[x_api_key] = []

    # Keep only timestamps in current window
    RATE_LIMIT[x_api_key] = [
        t for t in RATE_LIMIT[x_api_key] if now - t < WINDOW
    ]

    if len(RATE_LIMIT[x_api_key]) >= MAX_REQUESTS:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    RATE_LIMIT[x_api_key].append(now)