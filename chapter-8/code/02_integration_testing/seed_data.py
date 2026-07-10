"""Helper to seed test data into the database."""
from database import db


def seed_test_data():
    """Insert sample users and products for testing."""
    db.insert("users", {"name": "Alice", "email": "alice@example.com"})
    db.insert("users", {"name": "Bob", "email": "bob@example.com"})
    db.insert("products", {"name": "Widget", "price": 9.99})
    db.insert("products", {"name": "Gadget", "price": 24.99})
    db.insert("products", {"name": "Doohickey", "price": 4.99})
