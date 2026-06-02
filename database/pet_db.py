import sqlite3

from database.config import DB_PATH


def connect():
    return sqlite3.connect(DB_PATH)


def create_table():
    conn = connect()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS pets (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT,
            name       TEXT,
            species    TEXT,
            breed      TEXT,
            age        INTEGER,
            weight     REAL,
            notes      TEXT,
            image      TEXT
        )
    """)

    conn.commit()
    conn.close()


def add_pet(username, name, species, breed, age, weight, notes="", image=""):
    conn = connect()
    c = conn.cursor()

    c.execute("""
        INSERT INTO pets(username, name, species, breed, age, weight, notes, image)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (username, name, species, breed, age, weight, notes, image))

    conn.commit()
    conn.close()


def get_pets(username):
    conn = connect()
    c = conn.cursor()

    c.execute("""
        SELECT id, name, species, breed, age, weight, notes, image
        FROM pets
        WHERE username=?
        ORDER BY id DESC
    """, (username,))

    rows = c.fetchall()
    conn.close()
    return rows


def update_pet(pet_id, name, species, breed, age, weight, notes, image):
    conn = connect()
    c = conn.cursor()

    c.execute("""
        UPDATE pets
        SET name=?, species=?, breed=?, age=?, weight=?, notes=?, image=?
        WHERE id=?
    """, (name, species, breed, age, weight, notes, image, pet_id))

    conn.commit()
    conn.close()


def delete_pet(pet_id, username):
    conn = connect()
    c = conn.cursor()

    c.execute(
        "DELETE FROM pets WHERE id=? AND username=?",
        (pet_id, username)
    )

    conn.commit()
    conn.close()