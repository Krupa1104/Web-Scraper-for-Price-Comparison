from flask import Blueprint, jsonify, request

bp = Blueprint("compare_api", __name__)

@bp.route("/compare", methods=["GET"])
def compare_prices():
    """Return sample comparison data for a product_id."""
    product_id = request.args.get("product_id")

    if not product_id:
        return jsonify({"error": "product_id is required"}), 400

    results = [
        {"source": "Amazon", "price": 999, "timestamp": "2025-11-02T12:00:00Z"},
        {"source": "Flipkart", "price": 950, "timestamp": "2025-11-02T12:01:00Z"}
    ]
    prices = [r["price"] for r in results]

    response = {
        "product_id": product_id,
        "results": results,
        "min_price": min(prices),
        "max_price": max(prices),
        "avg_price": sum(prices) / len(prices)
    }

    return jsonify(response), 200
