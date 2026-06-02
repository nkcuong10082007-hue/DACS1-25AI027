import hashlib
import sqlite3

from database.config import DB_PATH


def get_connection():
    return sqlite3.connect(DB_PATH)


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def create_user_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            contact  TEXT,
            address  TEXT,
            role     TEXT DEFAULT 'user'
        )
    """)

    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]

    if "address" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN address TEXT")

    if "role" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'")

    cursor.execute("SELECT id FROM users WHERE username='admin'")
    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO users(username, password, contact, address, role) VALUES (?, ?, ?, ?, ?)",
            ("admin", hash_password("admin123"), "admin@petshop.com", "Admin address", "admin")
        )

    conn.commit()
    conn.close()


def add_user(username, password, contact, address):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users(username, password, contact, address, role) VALUES (?, ?, ?, ?, ?)",
            (username, hash_password(password), contact, address, "user")
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def check_login(username, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, username, role FROM users WHERE username=? AND password=?",
        (username, hash_password(password))
    )

    user = cursor.fetchone()
    conn.close()
    return user


def reset_password(username, contact, new_password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET password=? WHERE username=? AND contact=?",
        (hash_password(new_password), username, contact)
    )

    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    return success


def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, contact, address, role
        FROM users
        WHERE username != 'admin'
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows