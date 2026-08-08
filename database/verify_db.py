"""
database/verify_db.py

Quick sanity check: connects to the database and prints
every table's name and its columns, so we can confirm
db_setup.py built the schema correctly.

Run with:
    python database/verify_db.py
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "food_drive.db"


def verify_schema() -> None:
    """Print every table and its columns from the database."""
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # sqlite_master is a built-in table SQLite maintains itself,
    # listing every table, index, and trigger in the database.
    # We filter to type='table' and exclude SQLite's own
    # internal bookkeeping tables (which start with 'sqlite_').
    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name NOT LIKE 'sqlite_%';
    """)
    tables = cursor.fetchall()

    if not tables:
        print("No tables found — did db_setup.py run successfully?")
    else:
        print(f"Found {len(tables)} table(s):\n")
        for (table_name,) in tables:
            print(f"  {table_name}")
            # PRAGMA table_info() is SQLite's way of asking
            # "what columns does this table have, and what
            # are their types?"
            cursor.execute(f"PRAGMA table_info({table_name});")
            for column in cursor.fetchall():
                # column is a tuple: (col_id, name, type, notnull, default, pk)
                col_name, col_type = column[1], column[2]
                print(f"      - {col_name} ({col_type})")
            print()

    connection.close()


if __name__ == "__main__":
    verify_schema()
    