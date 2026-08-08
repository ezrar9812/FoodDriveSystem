"""
database/db_setup.py

Creates the SQLite database and all tables for the
Smart Food Drive Inventory & Distribution Management System.

Run this file directly to (re)initialize the database:
    python database/db_setup.py
"""

import sqlite3
from pathlib import Path

# Path to the database file. Path(__file__).parent means
# "the folder this script lives in" — so the .db file is
# always created inside database/, no matter where you run
# the script from.
DB_PATH = Path(__file__).parent / "food_drive.db"


def get_connection() -> sqlite3.Connection:
    """
    Open (or create) a connection to the SQLite database file.

    Returns:
        sqlite3.Connection: an open connection object.
    """
    connection = sqlite3.connect(DB_PATH)

    # SQLite does NOT enforce foreign keys by default.
    # This line turns that enforcement ON for this connection,
    # so a rule like "distributions.item_id must exist in
    # inventory" is actually checked by the database itself.
    connection.execute("PRAGMA foreign_keys = ON;")

    return connection


def create_tables(connection: sqlite3.Connection) -> None:
    """
    Create all tables if they do not already exist.

    Using 'CREATE TABLE IF NOT EXISTS' means this function is
    safe to run every time the app starts — it won't wipe out
    existing data or throw an error if the tables are already there.

    Args:
        connection (sqlite3.Connection): an open database connection.
    """
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            role TEXT NOT NULL DEFAULT 'volunteer'
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category_id INTEGER,
            quantity INTEGER NOT NULL DEFAULT 0,
            unit TEXT NOT NULL,
            expiration_date TEXT,
            date_added TEXT NOT NULL DEFAULT (date('now')),
            FOREIGN KEY (category_id) REFERENCES categories (category_id)
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS distributions (
            distribution_id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            quantity_distributed INTEGER NOT NULL,
            date_distributed TEXT NOT NULL DEFAULT (date('now')),
            recipient TEXT,
            user_id INTEGER,
            FOREIGN KEY (item_id) REFERENCES inventory (item_id),
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            timestamp TEXT NOT NULL DEFAULT (datetime('now')),
            details TEXT,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        );
    """)

    # Nothing is actually written to the .db file until you commit.
    connection.commit()


def initialize_database() -> None:
    """
    Convenience function: opens a connection, creates all
    tables, and closes the connection cleanly. This is the
    one function the rest of the app will call.
    """
    connection = get_connection()
    try:
        create_tables(connection)
        print(f"Database ready at {DB_PATH}")
    finally:
        connection.close()


# This block only runs when you execute this file directly
# (python database/db_setup.py) — NOT when another file
# imports functions from it. It's the standard Python entry point.
if __name__ == "__main__":
    initialize_database()
    