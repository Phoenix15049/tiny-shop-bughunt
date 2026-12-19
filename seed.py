"""Create a fresh shop.db with sample data.

Run:  python seed.py
"""
import os
import sqlite3

DATABASE = "shop.db"

SCHEMA = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price INTEGER NOT NULL,      -- price in Toman
    stock INTEGER NOT NULL
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    total INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL,
    price INTEGER NOT NULL
);
"""

USERS = [
    ("ali", "ali12345"),
    ("sara", "sara12345"),
    ("admin", "admin12345"),
]

PRODUCTS = [
    ("USB Cable", 150_000, 40),
    ("Wireless Mouse", 650_000, 15),
    ("Keyboard", 1_200_000, 10),
    ("Laptop Stand", 900_000, 8),
    ("Headphones", 2_300_000, 5),
    ("Webcam", 1_800_000, 6),
    ("Phone Charger", 450_000, 25),
    ("Power Bank", 1_100_000, 12),
    ("HDMI Cable", 300_000, 30),
    ("Monitor 24 inch", 9_500_000, 3),
    ("Mouse Pad", 120_000, 50),
    ("USB Hub", 700_000, 9),
]


def main():
    if os.path.exists(DATABASE):
        os.remove(DATABASE)

    db = sqlite3.connect(DATABASE)
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO users (username, password) VALUES (?, ?)", USERS)
    db.executemany(
        "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)", PRODUCTS
    )

    # Sara already has one order (order id 1)
    db.execute("INSERT INTO orders (user_id, total) VALUES (2, 3100000)")
    db.execute(
        "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (1, 5, 1, 2300000)"
    )
    db.execute(
        "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (1, 1, 1, 150000)"
    )
    db.execute(
        "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (1, 2, 1, 650000)"
    )

    db.commit()
    db.close()
    print("Database created: shop.db")


if __name__ == "__main__":
    main()
