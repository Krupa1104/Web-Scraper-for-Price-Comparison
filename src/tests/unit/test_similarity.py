from src.api.compare_api import similar

def test_similar_match():
    assert similar("Apple iPhone 15", "iPhone 15 Pro Max", threshold=40)

def test_similar_no_match():
    assert not similar("Washing Machine", "Bluetooth Speaker", threshold=70)

def test_similar_edge_cases():
    assert not similar("", "Hello")
    assert not similar(None, "Hello")
    assert not similar("Product", None)
