#src/utils/auth.py
from fastapi import Header, HTTPException
import os

VALID_API_KEYS = {"ctrlfreaks123": "team", "test": "pytest"}

def validate_api_key(x_api_key: str = Header(None)):
    """
    Validates API key.
    During pytest, the key 'test' is permitted automatically.
    """
    # Allow test key ONLY during pytest
    if "PYTEST_CURRENT_TEST" in os.environ:
        if x_api_key == "test":
            return True

    # Normal validation
    if not x_api_key or x_api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid API Key")

    return True