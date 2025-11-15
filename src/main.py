# src/main.py
from fastapi import FastAPI
from src.api.register_api import app as register_app
from src.api.compare_api import router as compare_router
from src.api.debug_api import router as debug_router   # <-- ADD THIS

app = register_app
app.include_router(compare_router)
app.include_router(debug_router)   # <-- ADD THIS

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)
