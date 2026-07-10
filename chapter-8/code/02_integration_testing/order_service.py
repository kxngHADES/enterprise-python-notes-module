"""
BEFORE: Order creation service with no integration tests.
Schema changes, foreign key violations, or type mismatches
will only be discovered in production.
"""
from database import db


def calculate_total(product_ids: list[int]) -> float:
    """Calculate the total price for a list of product IDs."""
    total = 0.0
    for pid in product_ids:
        product = db.find_one("products", pid)
        if product:
            total += product["price"]
    return total


def create_order(user_id: int, product_ids: list[int]) -> dict:
    """Create an order in the database.

    Problems that won't be caught without integration tests:
    - What if the 'orders' table schema changed (e.g. column renamed)?
    - What if 'product_ids' is empty?
    - What if 'user_id' doesn't exist in the users table?
    - What if calculate_total returns Decimal but DB expects REAL?
    """
    # Check user exists
    user = db.find_one("users", user_id)
    if not user:
        raise ValueError(f"User with id {user_id} does not exist")

    total = calculate_total(product_ids)

    order = db.insert("orders", {
        "user_id": user_id,
        "status": "pending",
        "total": total,
    })

    # Insert order items
    for pid in product_ids:
        db.insert("order_items", {
            "order_id": order,
            "product_id": pid,
            "quantity": 1,
        })

    return db.find_one("orders", order)
