# src/utils/auth.py
from fastapi import Header, HTTPException
from time import time

# ✅ Valid API keys
VALID_API_KEYS = {"ctrlfreaks123": "team"}

# ✅ In-memory request counter for rate limiting
RATE_LIMIT = {}
MAX_REQUESTS = 10
WINDOW = 60  # seconds

def validate_api_key(x_api_key: str = Header(...)):
    """Validate API key header"""
    if x_api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid API Key")

    # Rate limiting logic
    now = time()
    user_requests = RATE_LIMIT.get(x_api_key, [])

    # keep only recent requests (within 1 minute)
    user_requests = [t for t in user_requests if now - t < WINDOW]

    if len(user_requests) >= MAX_REQUESTS:
        raise HTTPException(status_code=429, detail="Rate limit exceeded (10 per minute)")

    user_requests.append(now)
    RATE_LIMIT[x_api_key] = user_requests
