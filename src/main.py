# src/main.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

# Routers
from src.api.compare_api import router as compare_router
from src.api.register_api import router as register_router

# Utils
from src.utils.auth import verify_token

# Middleware
from src.middleware.rate_limit import RateLimiter

app = FastAPI(title="Ctrl-Freaks Price Comparison API")

# Initialize RateLimiter (example: 5 requests per minute per IP)
rate_limiter = RateLimiter(max_requests=5, period_seconds=60)

# --------------------
# Rate Limiting Middleware
# --------------------
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    if not rate_limiter.allow_request(client_ip):
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Try again later."}
        )
    response = await call_next(request)
    return response

# --------------------
# Authentication Middleware
# --------------------
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    # Skip auth for registration endpoint
    if request.url.path.startswith("/auth/register"):
        return await call_next(request)

    # Expect Authorization header: Bearer <token>
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return JSONResponse(status_code=401, content={"detail": "Unauthorized"})

    token = auth_header.split(" ")[1]
    if not verify_token(token):
        return JSONResponse(status_code=401, content={"detail": "Invalid token"})
    
    return await call_next(request)

# --------------------
# Include Routers
# --------------------
app.include_router(register_router, prefix="/auth")       # e.g., /auth/register
app.include_router(compare_router, prefix="/products")    # e.g., /products/compare

# --------------------
# Root Endpoint
# --------------------
@app.get("/")
async def root():
    return {"message": "Ctrl-Freaks Price Comparison API is running!"}
