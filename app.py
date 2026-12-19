"""Tiny Shop - a very small shop API.

Users can log in, see products, and place orders.
"""
import sqlite3

from flask import Flask, g, jsonify, request, session

DATABASE = "shop.db"
PER_PAGE = 5

app = Flask(__name__)
app.secret_key = "dev-secret-123"


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def current_user_id():
    return session.get("user_id")


def login_required():
    if current_user_id() is None:
        return jsonify({"error": "please log in"}), 401
    return None


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return jsonify({"message": "Tiny Shop API is running. See README.md"})


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username", "")
    password = data.get("password", "")

    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()

    if user is None:
        return jsonify({"error": "wrong username or password"}), 401

    session["user_id"] = user["id"]
    return jsonify({"message": "logged in", "user_id": user["id"]})


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "logged out"})


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------

@app.route("/products")
def list_products():
    page = int(request.args.get("page", 1))
    offset = page * PER_PAGE

    db = get_db()
    rows = db.execute(
        "SELECT id, name, price, stock FROM products ORDER BY id LIMIT ? OFFSET ?",
        (PER_PAGE, offset),
    ).fetchall()
    return jsonify({"page": page, "products": [dict(r) for r in rows]})


@app.route("/products/search")
def search_products():
    q = request.args.get("q", "")

    db = get_db()
    rows = db.execute(
        f"SELECT id, name, price, stock FROM products WHERE name LIKE '%{q}%'"
    ).fetchall()
    return jsonify({"results": [dict(r) for r in rows]})


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

@app.route("/orders", methods=["POST"])
def create_order():
    error = login_required()
    if error:
        return error

    data = request.get_json() or {}
    items = data.get("items", [])
    if not items:
        return jsonify({"error": "order is empty"}), 400

    db = get_db()
    total = 0

    # check stock and calculate total
    for item in items:
        product = db.execute(
            "SELECT * FROM products WHERE id = ?", (item["product_id"],)
        ).fetchone()
        if product is None:
            return jsonify({"error": f"product {item['product_id']} not found"}), 404
        if item["quantity"] > product["stock"]:
            return jsonify({"error": f"not enough stock for {product['name']}"}), 400
        total += item["price"] * item["quantity"]

    cur = db.execute(
        "INSERT INTO orders (user_id, total) VALUES (?, ?)",
        (current_user_id(), total),
    )
    order_id = cur.lastrowid

    for item in items:
        db.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, price) "
            "VALUES (?, ?, ?, ?)",
            (order_id, item["product_id"], item["quantity"], item["price"]),
        )
    db.execute(
        "UPDATE products SET stock = stock - ? WHERE id = ?",
        (item["quantity"], item["product_id"]),
    )

    db.commit()
    return jsonify({"message": "order created", "order_id": order_id, "total": total}), 201


@app.route("/orders")
def list_my_orders():
    error = login_required()
    if error:
        return error

    db = get_db()
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (current_user_id(),)
    ).fetchall()

    result = []
    for order in orders:
        items = db.execute(
            "SELECT * FROM order_items WHERE order_id = ?", (order["id"],)
        ).fetchall()
        item_list = []
        for it in items:
            product = db.execute(
                "SELECT name FROM products WHERE id = ?", (it["product_id"],)
            ).fetchone()
            item_list.append(
                {
                    "product": product["name"],
                    "quantity": it["quantity"],
                    "price": it["price"],
                }
            )
        result.append({"id": order["id"], "total": order["total"], "items": item_list})

    return jsonify({"orders": result})


@app.route("/orders/<int:order_id>")
def get_order(order_id):
    error = login_required()
    if error:
        return error

    db = get_db()
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None:
        return jsonify({"error": "order not found"}), 404

    items = db.execute(
        "SELECT p.name, oi.quantity, oi.price FROM order_items oi "
        "JOIN products p ON p.id = oi.product_id WHERE oi.order_id = ?",
        (order_id,),
    ).fetchall()
    return jsonify(
        {
            "id": order["id"],
            "user_id": order["user_id"],
            "total": order["total"],
            "items": [dict(i) for i in items],
        }
    )


if __name__ == "__main__":
    app.run(debug=True)
