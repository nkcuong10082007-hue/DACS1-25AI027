import sqlite3

from database.config import DB_PATH


def connect():
    return sqlite3.connect(DB_PATH)


def create_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS health_history (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            pet_name TEXT,
            weight   REAL,
            age      INTEGER,
            symptoms TEXT,
            result   TEXT,
            date     TEXT DEFAULT (date('now','localtime'))
        )
    """)

    conn.commit()
    conn.close()


def save_health(username, pet_name, weight, age, symptoms, result):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO health_history(username, pet_name, weight, age, symptoms, result)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (username, pet_name, weight, age, symptoms, result))

    conn.commit()
    conn.close()


def get_history(username=None):
    conn = connect()
    cursor = conn.cursor()

    if username:
        cursor.execute("""
            SELECT pet_name, weight, age, symptoms, result, date
            FROM health_history
            WHERE username=?
            ORDER BY id DESC
        """, (username,))
    else:
        cursor.execute("""
            SELECT pet_name, weight, age, symptoms, result, date
            FROM health_history
            ORDER BY id DESC
        """)

    rows = cursor.fetchall()
    conn.close()
    return rows