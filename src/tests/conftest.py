import os
import pytest

@pytest.fixture(scope="session", autouse=True)
def enable_test_mode():
    os.environ["TESTING"] = "true"
    yield
    os.environ.pop("TESTING", None)

from src.db.database import products_col, price_history_col

@pytest.fixture(autouse=True)
def clean_db():
    products_col.delete_many({})
    price_history_col.delete_many({})
    yield
