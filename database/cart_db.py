import json
import sqlite3

from database.config import DB_PATH


def connect():
    return sqlite3.connect(DB_PATH)


def create_tables():
    conn = connect()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS cart (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT,
            product_id INTEGER,
            quantity   INTEGER DEFAULT 1
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT,
            items_json TEXT,
            total      INTEGER,
            status     TEXT DEFAULT 'Đang xử lý',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    conn.commit()
    conn.close()


def add_to_cart(username, product_id):
    conn = connect()
    c = conn.cursor()

    c.execute("SELECT id, quantity FROM cart WHERE username=? AND product_id=?", (username, product_id))
    row = c.fetchone()

    if row:
        c.execute("UPDATE cart SET quantity=quantity+1 WHERE id=?", (row[0],))
    else:
        c.execute(
            "INSERT INTO cart(username, product_id, quantity) VALUES (?, ?, 1)",
            (username, product_id)
        )

    conn.commit()
    conn.close()


def get_cart(username):
    conn = connect()
    c = conn.cursor()

    c.execute("""
        SELECT c.id, p.id, p.name, p.price, c.quantity, p.image
        FROM cart c
        JOIN products p ON c.product_id = p.id
        WHERE c.username=?
        ORDER BY c.id DESC
    """, (username,))

    rows = c.fetchall()
    conn.close()
    return rows


def update_cart_qty(cart_id, quantity):
    conn = connect()
    c = conn.cursor()

    if quantity <= 0:
        c.execute("DELETE FROM cart WHERE id=?", (cart_id,))
    else:
        c.execute("UPDATE cart SET quantity=? WHERE id=?", (quantity, cart_id))

    conn.commit()
    conn.close()


def remove_from_cart(cart_id):
    conn = connect()
    c = conn.cursor()
    c.execute("DELETE FROM cart WHERE id=?", (cart_id,))
    conn.commit()
    conn.close()


def clear_cart(username):
    conn = connect()
    c = conn.cursor()
    c.execute("DELETE FROM cart WHERE username=?", (username,))
    conn.commit()
    conn.close()


def place_order(username, items_json, total):
    conn = connect()
    c = conn.cursor()

    c.execute(
        "INSERT INTO orders(username, items_json, total) VALUES (?, ?, ?)",
        (username, items_json, total)
    )

    order_id = c.lastrowid
    conn.commit()
    conn.close()
    return order_id


def checkout(username):
    from database.product_db import get_product_stock, update_quantity

    items = get_cart(username)
    if not items:
        return False, "Giỏ hàng đang trống"

    for _, product_id, name, _, qty, _ in items:
        stock = get_product_stock(product_id)
        if qty > stock:
            return False, f"Sản phẩm '{name}' chỉ còn {stock} món"

    total = sum(price * qty for _, _, _, price, qty, _ in items)
    items_json = json.dumps([
        {"product_id": product_id, "name": name, "qty": qty, "price": price}
        for _, product_id, name, price, qty, _ in items
    ], ensure_ascii=False)

    place_order(username, items_json, total)

    for _, product_id, _, _, qty, _ in items:
        update_quantity(product_id, -qty)

    clear_cart(username)
    return True, "Đặt hàng thành công"


def cancel_order(order_id, username=None):
    from database.product_db import update_quantity

    conn = connect()
    c = conn.cursor()

    if username:
        c.execute(
            "SELECT items_json, status FROM orders WHERE id=? AND username=?",
            (order_id, username)
        )
    else:
        c.execute(
            "SELECT items_json, status FROM orders WHERE id=?",
            (order_id,)
        )

    row = c.fetchone()
    if not row:
        conn.close()
        return False

    items_json, status = row
    if username and status.strip() != "Đang xử lý":
        conn.close()
        return False

    try:
        items = json.loads(items_json)
    except Exception:
        items = []

    for item in items:
        product_id = item.get("product_id")
        qty = item.get("qty", 0)
        if product_id and qty:
            update_quantity(product_id, qty)

    if username:
        c.execute("DELETE FROM orders WHERE id=? AND username=?", (order_id, username))
    else:
        c.execute("DELETE FROM orders WHERE id=?", (order_id,))

    conn.commit()
    conn.close()
    return True


def get_orders(username=None):
    conn = connect()
    c = conn.cursor()

    if username:
        c.execute("""
            SELECT id, username, items_json, total, status, created_at
            FROM orders
            WHERE username=?
            ORDER BY id DESC
        """, (username,))
    else:
        c.execute("""
            SELECT id, username, items_json, total, status, created_at
            FROM orders
            ORDER BY id DESC
        """)

    rows = c.fetchall()
    conn.close()
    return rows


def update_order_status(order_id, status):
    conn = connect()
    c = conn.cursor()

    c.execute(
        "UPDATE orders SET status=? WHERE id=?",
        (status, order_id)
    )

    conn.commit()
    conn.close()


def delete_order(order_id):
    conn = connect()
    c = conn.cursor()
    c.execute("DELETE FROM orders WHERE id=?", (order_id,))
    conn.commit()
    conn.close()
