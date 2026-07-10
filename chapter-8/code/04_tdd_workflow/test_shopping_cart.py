"""
TDD: Tests are written BEFORE the implementation.

Each test drives the design of the ShoppingCart class.
Run ALL tests to see the final result after implementing everything.

Run with: pytest test_shopping_cart.py -v

TDD process:
  1. RED:   Write a test → it fails (no implementation yet)
  2. GREEN: Write minimum code to pass the test
  3. REFACTOR: Clean up while tests stay green
  4. Repeat
"""
import pytest
from shopping_cart import ShoppingCart


class TestShoppingCart:
    """
    Step 1 (RED): Write test for empty cart.
    Step 2 (GREEN): Implement ShoppingCart.total() to return 0.0.
    """

    def test_empty_cart_total(self):
        """A new cart should have a total of 0."""
        cart = ShoppingCart()
        assert cart.total() == 0.0

    """
    Step 3 (RED): Write test for adding an item.
    Step 4 (GREEN): Implement add_item() and update total().
    """

    def test_add_item_increases_total(self):
        """Adding one item should increase the total."""
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        assert cart.total() == 1.50

    """
    Step 5 (RED): Write test for multiple items.
    Step 6 (GREEN): total() should sum all items.
    """

    def test_cart_with_multiple_items(self):
        """Cart with multiple items should sum their prices."""
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        cart.add_item("Banana", 0.75)
        cart.add_item("Cherry", 2.00)
        assert cart.total() == 4.25
        assert len(cart) == 3

    """
    Step 7 (RED): Write test for removing an item.
    Step 8 (GREEN): Implement remove_item().
    """

    def test_remove_item(self):
        """Removing an item should decrease the total."""
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        cart.add_item("Banana", 0.75)
        cart.remove_item("Apple")
        assert cart.total() == 0.75
        assert len(cart) == 1

    def test_remove_nonexistent_item_does_nothing(self):
        """Removing an item that isn't in the cart should be a no-op."""
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        cart.remove_item("Orange")  # Not in cart
        assert cart.total() == 1.50
        assert len(cart) == 1

    """
    Step 9 (RED): Write test for clearing the cart.
    Step 10 (GREEN): Implement clear().
    """

    def test_clear_cart(self):
        """Clearing the cart should reset total to 0."""
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        cart.add_item("Banana", 0.75)
        cart.clear()
        assert cart.total() == 0.0
        assert len(cart) == 0

    """
    Step 11 (RED): Write test for edge cases.
    Step 12 (GREEN): Handle zero/negative prices, duplicate names.
    """

    def test_add_item_with_zero_price(self):
        """Items with zero price should be allowed."""
        cart = ShoppingCart()
        cart.add_item("Freebie", 0.0)
        assert cart.total() == 0.0
        assert len(cart) == 1

    def test_add_item_with_negative_price(self):
        """Negative price items affect total accordingly."""
        cart = ShoppingCart()
        cart.add_item("Discount", -5.00)
        assert cart.total() == -5.00

    def test_multiple_items_same_name(self):
        """Multiple items with the same name should each be tracked."""
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        cart.add_item("Apple", 1.50)
        assert cart.total() == 3.00
        assert len(cart) == 2

    """
    Step 13 (RED): Write test for __contains__.
    Step 14 (GREEN): Implement __contains__.
    """

    def test_cart_contains_item(self):
        """Check if an item exists in the cart by name."""
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        assert ("Apple" in cart) is True
        assert ("Orange" in cart) is False
