import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).with_name("feedback.db")


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                label TEXT NOT NULL,
                score INTEGER NOT NULL,
                theme TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def insert_review(text: str, label: str, score: int, theme: str):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO reviews (text, label, score, theme)
            VALUES (?, ?, ?, ?)
            """,
            (text, label, score, theme),
        )
        return cursor.lastrowid


def insert_reviews(reviews):
    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO reviews (text, label, score, theme)
            VALUES (?, ?, ?, ?)
            """,
            [
                (review[0], review[1].label, review[1].score, review[1].theme)
                for review in reviews
            ],
        )


def get_reviews():
    with get_connection() as connection:
        return [
            dict(row)
            for row in connection.execute(
                """
                SELECT id, text, label, score, theme, created_at
                FROM reviews
                ORDER BY id DESC
                """
            )
        ]
