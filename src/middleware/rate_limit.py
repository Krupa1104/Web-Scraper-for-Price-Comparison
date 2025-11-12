import time
from fastapi import HTTPException, Request

# Dictionary to track requests per client IP
requests_log = {}

# Rate limit settings
MAX_REQUESTS = 5      # max requests per window
WINDOW_SECONDS = 60   # window duration in seconds

def rate_limit(request: Request):
    """
    Raises HTTP 429 if the client exceeds MAX_REQUESTS within WINDOW_SECONDS.
    """
    client_id = request.client.host
    now = time.time()

    if client_id not in requests_log:
        requests_log[client_id] = []

    # Remove timestamps outside the current window
    requests_log[client_id] = [
        ts for ts in requests_log[client_id]
        if now - ts < WINDOW_SECONDS
    ]

    if len(requests_log[client_id]) >= MAX_REQUESTS:
        raise HTTPException(status_code=429, detail="Too Many Requests")

    # Log current request
    requests_log[client_id].append(now)
