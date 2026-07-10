"""
BEFORE: Simple in-memory database used by order_service.
No integration tests — schema changes or type mismatches go unnoticed.
"""
import sqlite3
from typing import Any
from collections import defaultdict


class Database:
    """Minimal in-memory database for demo purposes."""

    def __init__(self):
        self.conn = None
        self.tables_created = False

    def connect(self, db_path: str = ":memory:"):
        """Connect to SQLite database."""
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def disconnect(self):
        """Close connection."""
        if self.conn:
            self.conn.close()
            self.conn = None

    def create_tables(self):
        """Create the schema."""
        if not self.conn:
            raise RuntimeError("Not connected")
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            );
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                total REAL NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (order_id) REFERENCES orders(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
        """)
        self.conn.commit()
        self.tables_created = True

    def drop_tables(self):
        """Drop all tables for cleanup."""
        if not self.conn:
            return
        self.conn.executescript("""
            DROP TABLE IF EXISTS order_items;
            DROP TABLE IF EXISTS orders;
            DROP TABLE IF EXISTS products;
            DROP TABLE IF EXISTS users;
        """)
        self.conn.commit()
        self.tables_created = False

    def insert(self, table: str, data: dict) -> int:
        """Insert a row and return its ID."""
        if not self.conn:
            raise RuntimeError("Not connected")
        columns = ", ".join(data.keys())
        placeholders = ", ".join("?" for _ in data)
        values = tuple(data.values())
        cursor = self.conn.execute(
            f"INSERT INTO {table} ({columns}) VALUES ({placeholders})",
            values,
        )
        self.conn.commit()
        return cursor.lastrowid

    def find_one(self, table: str, row_id: int) -> dict | None:
        """Find a row by ID."""
        if not self.conn:
            raise RuntimeError("Not connected")
        cursor = self.conn.execute(
            f"SELECT * FROM {table} WHERE id = ?", (row_id,)
        )
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

    def find_all(self, table: str) -> list[dict]:
        """Return all rows from a table."""
        if not self.conn:
            raise RuntimeError("Not connected")
        cursor = self.conn.execute(f"SELECT * FROM {table}")
        return [dict(row) for row in cursor.fetchall()]


# Global instance for convenience
db = Database()
