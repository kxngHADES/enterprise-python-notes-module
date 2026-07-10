"""
AFTER: Integration tests using a real (in-memory) database.
These tests catch schema mismatches, foreign key violations,
and data flow issues that unit tests miss.

Run with: pytest test_order_integration.py -v
"""
import pytest
from database import db
from order_service import create_order, calculate_total
from seed_data import seed_test_data


class TestOrderIntegration:
    """Integration tests using a real SQLite database."""

    @pytest.fixture(autouse=True)
    def setup_db(self):
        """Set up fresh in-memory database before each test."""
        db.connect(":memory:")
        db.create_tables()
        seed_test_data()
        yield
        db.drop_tables()
        db.disconnect()

    def test_create_order_with_valid_data(self):
        """Create order for a user who exists with valid products."""
        order = create_order(user_id=1, product_ids=[1, 2])

        assert order["user_id"] == 1
        assert order["status"] == "pending"
        # Widget ($9.99) + Gadget ($24.99) = $34.98
        assert abs(order["total"] - 34.98) < 0.001

        # Verify it's actually persisted
        saved = db.find_one("orders", order["id"])
        assert saved is not None
        assert saved["user_id"] == 1

        # Verify order items were created
        items = db.find_all("order_items")
        assert len(items) == 2
        assert items[0]["order_id"] == order["id"]

    def test_create_order_with_single_product(self):
        """Order with a single product."""
        order = create_order(user_id=1, product_ids=[3])
        assert abs(order["total"] - 4.99) < 0.001

    def test_create_order_with_nonexistent_user(self):
        """Should raise ValueError for invalid user."""
        with pytest.raises(ValueError, match="User with id 999 does not exist"):
            create_order(user_id=999, product_ids=[1, 2])

    def test_create_order_with_empty_products(self):
        """Order with no products should have zero total."""
        order = create_order(user_id=1, product_ids=[])
        assert order["total"] == 0.0
        items = db.find_all("order_items")
        assert len(items) == 0

    def test_create_order_with_nonexistent_product(self):
        """Products that don't exist are skipped gracefully."""
        order = create_order(user_id=1, product_ids=[999])
        assert order["total"] == 0.0  # Unknown product skipped

    def test_multiple_orders_same_user(self):
        """User can place multiple orders."""
        order1 = create_order(user_id=1, product_ids=[1])
        order2 = create_order(user_id=1, product_ids=[2])

        assert order1["id"] != order2["id"]
        all_orders = db.find_all("orders")
        assert len(all_orders) == 2

    def test_calculate_total_for_multiple_products(self):
        """Integration: calculate_total uses real DB data."""
        total = calculate_total([1, 2, 3])
        # Widget (9.99) + Gadget (24.99) + Doohickey (4.99) = 39.97
        assert abs(total - 39.97) < 0.001

    def test_database_cleanup_between_tests(self):
        """Each test starts with a clean database."""
        # Only seed data, no orders
        orders = db.find_all("orders")
        assert len(orders) == 0  # Clean slate!

    def test_order_with_decimal_precision(self):
        """Total should handle floating-point correctly."""
        order = create_order(user_id=1, product_ids=[1])
        # 9.99 should not become 9.990000000000002 due to float issues
        total = order["total"]
        assert total == 9.99  # Exact match with REAL column
