"""Spice Garden: a tiny restaurant ordering app used as the demo for the CI/CD pipeline."""
import os
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "dev")
MESSAGE = "Hello from the DevOps CI/CD mini project!"

# In-memory data (kept simple on purpose - the focus is the pipeline, not the database)
_DISHES = [
    (1, "Masala Dosa", "Tiffin", 80, "\U0001F95E"),
    (2, "Idli Sambar", "Tiffin", 60, "\U0001F35A"),
    (3, "Paneer Butter Masala", "Main", 220, "\U0001F35B"),
    (4, "Chicken Biryani", "Main", 250, "\U0001F357"),
    (5, "Veg Fried Rice", "Main", 160, "\U0001F35C"),
    (6, "Parotta Kurma", "Main", 120, "\U0001F959"),
    (7, "Filter Coffee", "Drinks", 40, "\u2615"),
    (8, "Gulab Jamun", "Dessert", 70, "\U0001F36E"),
]
MENU = [
    {"id": i, "name": n, "category": c, "price": p, "emoji": e} for i, n, c, p, e in _DISHES
]
ORDERS = []


def environment_name():
    """Staging runs on port 5001 and production on port 5002 (see the Jenkinsfile)."""
    port = request.host.rsplit(":", 1)[-1]
    return {"5001": "staging", "5002": "production"}.get(port, "local")


@app.get("/")
def index():
    # Browsers get the restaurant page, scripts and tests get JSON.
    best = request.accept_mimetypes.best_match(["application/json", "text/html"])
    if best == "text/html":
        return render_template("index.html", message=MESSAGE, version=APP_VERSION,
                               env=environment_name())
    return jsonify(message=MESSAGE, version=APP_VERSION)


@app.get("/health")
def health():
    """Used by Docker HEALTHCHECK and by the pipeline smoke test."""
    return jsonify(status="ok"), 200


@app.get("/api/menu")
def list_menu():
    return jsonify(MENU)


@app.get("/api/orders")
def list_orders():
    return jsonify(ORDERS)


@app.post("/api/orders")
def place_order():
    data = request.get_json(silent=True) or {}
    items = data.get("items")
    if not isinstance(items, list) or not items:
        return jsonify(error="items is required"), 400
    dishes = {dish["id"]: dish for dish in MENU}
    lines, total = [], 0
    for entry in items:
        try:
            dish = dishes[int(entry["id"])]
            qty = int(entry["qty"])
        except (KeyError, TypeError, ValueError):
            return jsonify(error="invalid item"), 400
        if not 1 <= qty <= 20:
            return jsonify(error="qty must be between 1 and 20"), 400
        lines.append({"name": dish["name"], "qty": qty, "price": dish["price"]})
        total += dish["price"] * qty
    order = {"id": len(ORDERS) + 1, "items": lines, "total": total, "status": "received"}
    ORDERS.append(order)
    return jsonify(order), 201


if __name__ == "__main__":
    # Container must listen on all interfaces
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))  # nosec B104
