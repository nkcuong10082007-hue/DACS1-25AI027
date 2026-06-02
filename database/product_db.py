import sqlite3
from database.config import DB_PATH


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_product_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        name     TEXT,
        price    INTEGER,
        quantity INTEGER,
        category TEXT DEFAULT 'Khác',
        image    TEXT
    )
    """)
    conn.commit()
    conn.close()


def add_product(name, price, quantity, image, category="Khác"):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO products (name, price, quantity, category, image)
        VALUES (?, ?, ?, ?, ?)
    """, (name, price, quantity, category, image))
    conn.commit()
    conn.close()


def get_all_products(keyword="", category=""):
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT id, name, price, quantity, category, image FROM products WHERE 1=1"
    params = []

    if keyword:
        query += " AND name LIKE ?"
        params.append(f"%{keyword}%")

    if category and category != "Tất cả":
        query += " AND category=?"
        params.append(category)

    query += " ORDER BY id DESC"

    cursor.execute(query, params)
    products = cursor.fetchall()
    conn.close()
    return products


def get_product(product_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, price, quantity, category, image FROM products WHERE id=?",
        (product_id,)
    )
    product = cursor.fetchone()
    conn.close()
    return product


def get_product_stock(product_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT quantity FROM products WHERE id=?", (product_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0


def update_product(product_id, name, price, quantity, category, image):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE products
        SET name=?, price=?, quantity=?, category=?, image=?
        WHERE id=?
    """, (name, price, quantity, category, image, product_id))
    conn.commit()
    conn.close()


def delete_product(product_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cart WHERE product_id=?", (product_id,))
    cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()


def update_quantity(product_id, delta):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT quantity FROM products WHERE id=?", (product_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return False

    new_quantity = row[0] + delta
    if new_quantity < 0:
        conn.close()
        return False

    cursor.execute(
        "UPDATE products SET quantity=? WHERE id=?",
        (new_quantity, product_id)
    )
    conn.commit()
    conn.close()
    return True
