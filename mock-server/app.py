import json
import os

from flask import Flask, abort, jsonify, request

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "customers.json")


def load_customers():
    with open(DATA_FILE, "r") as f:
        return json.load(f)


@app.route("/api/health")
def health():
    return jsonify({"status": "healthy"})


@app.route("/api/customers")
def get_customers():
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except ValueError:
        abort(400, description="page and limit must be integers")

    if page < 1 or limit < 1:
        abort(400, description="page and limit must be positive integers")

    customers = load_customers()
    start = (page - 1) * limit
    end = start + limit

    return jsonify({
        "data": customers[start:end],
        "total": len(customers),
        "page": page,
        "limit": limit,
    })


@app.route("/api/customers/<customer_id>")
def get_customer(customer_id):
    customers = load_customers()
    for customer in customers:
        if customer["customer_id"] == customer_id:
            return jsonify(customer)
    abort(404, description="Customer not found")


@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": str(e.description)}), 400


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": str(e.description)}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
