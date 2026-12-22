
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_PATH = PROJECT_ROOT / "data" / "ai_refill_caller.db"
SCHEMA_PATH = PROJECT_ROOT / "database" / "schema.sql"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with get_connection() as connection:
        schema = SCHEMA_PATH.read_text()
        connection.executescript(schema)

    print("Database initialized successfully!")
    print(f"Database location: {DATABASE_PATH}")


if __name__ == "__main__":
    initialize_database()
