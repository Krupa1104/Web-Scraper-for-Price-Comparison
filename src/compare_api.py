# src/compare_api.py
from flask import Blueprint, jsonify, request

# Step 1: Create the Blueprint
bp = Blueprint("compare_api", __name__)

# Step 2: Define the /compare route
@bp.route("/compare", methods=["GET"])
def compare_prices():
    """
    Basic skeleton for /compare API.
    For now, just checks if product_id is passed and returns dummy data.
    """
    product_id = request.args.get("product_id")

    if not product_id:
        return jsonify({"error": "product_id is required"}), 400

    # Dummy placeholder response — logic will come later
    response = {
        "product_id": product_id,
        "results": [],
        "min_price": None,
        "max_price": None,
        "avg_price": None
    }

    return jsonify(response), 200
