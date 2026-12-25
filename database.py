
import sqlite3
from datetime import datetime

DATABASE = "weather.db"


def get_connection():
    return sqlite3.connect(DATABASE)


def create_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT NOT NULL,
            searched_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_search(city):
    connection = get_connection()

    connection.execute(
        "INSERT INTO search_history (city, searched_at) VALUES (?, ?)",
        (
            city,
            datetime.now().strftime("%d-%m-%Y %I:%M %p")
        )
    )

    connection.commit()
    connection.close()


def get_history():
    connection = get_connection()

    cursor = connection.execute("""
        SELECT id, city, searched_at
        FROM search_history
        ORDER BY id DESC
    """)

    history = cursor.fetchall()
    connection.close()

    return history


def delete_history():
    connection = get_connection()

    connection.execute("DELETE FROM search_history")

    connection.commit()
    connection.close()
