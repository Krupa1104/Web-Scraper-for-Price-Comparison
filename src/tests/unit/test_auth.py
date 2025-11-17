import pytest
from src.utils.auth import validate_api_key
from fastapi import HTTPException

def test_valid_api_key():
    assert validate_api_key("ctrlfreaks123") is None

def test_invalid_api_key():
    with pytest.raises(HTTPException):
        validate_api_key("wrongkey")
