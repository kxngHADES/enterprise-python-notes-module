"""
ShoppingCart — implemented via TDD.

Step-by-step implementation driven by tests in test_shopping_cart.py.
"""
from dataclasses import dataclass


@dataclass
class Item:
    name: str
    price: float


class ShoppingCart:
    """A shopping cart that tracks items and their total price."""

    def __init__(self):
        self.items: list[Item] = []

    def add_item(self, name: str, price: float):
        """Add an item to the cart."""
        self.items.append(Item(name, price))

    def remove_item(self, name: str):
        """Remove the first occurrence of an item by name."""
        for i, item in enumerate(self.items):
            if item.name == name:
                del self.items[i]
                return
        # No-op if item not found

    def clear(self):
        """Remove all items from the cart."""
        self.items.clear()

    def total(self) -> float:
        """Calculate the total price of all items."""
        return sum(item.price for item in self.items)

    def __len__(self) -> int:
        """Return the number of items."""
        return len(self.items)

    def __contains__(self, name: str) -> bool:
        """Check if an item with the given name exists."""
        return any(item.name == name for item in self.items)
