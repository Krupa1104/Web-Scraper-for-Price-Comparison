# src/main.py
from fastapi import FastAPI
from src.api.register_api import app as register_app
from src.api.compare_api import router as compare_router

# Create a single FastAPI instance
app = register_app
app.include_router(compare_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)
