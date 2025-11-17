# tests/unit/test_rate_limit.py

import pytest
from fastapi import HTTPException
from src.utils.rate_limit import rate_limiter


class DummyReq:
    client = None


def test_rate_limit_allows_first_requests():
    rate_limiter(DummyReq(), x_api_key="test")


def test_rate_limit_exceeds_limit(monkeypatch):
    from src.utils import rate_limit
    rate_limit.RATE_LIMIT["spam"] = [1] * 20

    with pytest.raises(HTTPException):
        rate_limiter(DummyReq(), x_api_key="spam")
