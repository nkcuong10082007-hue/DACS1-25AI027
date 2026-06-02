import sqlite3

from database.config import DB_PATH


def connect():
    return sqlite3.connect(DB_PATH)


def create_tables():
    conn = connect()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT,
            type       TEXT,
            service    TEXT,
            date       TEXT,
            days       INTEGER DEFAULT 1,
            total      INTEGER DEFAULT 0,
            status     TEXT DEFAULT 'Chờ xác nhận',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    conn.commit()
    conn.close()


def add_booking(username, btype, service, date, days=1, total=0):
    conn = connect()
    c = conn.cursor()

    c.execute("""
        INSERT INTO bookings(username, type, service, date, days, total)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (username, btype, service, date, days, total))

    conn.commit()
    conn.close()


def get_bookings(username=None, btype=None):
    conn = connect()
    c = conn.cursor()

    query = """
        SELECT id, username, type, service, date, days, total, status, created_at
        FROM bookings
        WHERE 1=1
    """
    params = []

    if username:
        query += " AND username=?"
        params.append(username)

    if btype:
        query += " AND type=?"
        params.append(btype)

    query += " ORDER BY id DESC"

    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    return rows


def update_booking_status(booking_id, status):
    conn = connect()
    c = conn.cursor()

    c.execute(
        "UPDATE bookings SET status=? WHERE id=?",
        (status, booking_id)
    )

    conn.commit()
    conn.close()


def cancel_booking(booking_id, username):
    conn = connect()
    c = conn.cursor()

    c.execute(
        "DELETE FROM bookings WHERE id=? AND username=?",
        (booking_id, username)
    )

    conn.commit()
    conn.close()