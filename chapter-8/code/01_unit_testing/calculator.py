"""
BEFORE: Functions with no tests — bugs may go undiscovered.
"""
import re

def calculate_discount(price: float, user_tier: str) -> float:
    """Calculate discount based on user tier.

    >>> calculate_discount(100, "gold")
    80.0
    >>> calculate_discount(100, "silver")
    90.0
    >>> calculate_discount(100, "platinum")
    100.0
    """
    discounts = {"gold": 0.2, "silver": 0.1, "bronze": 0.05}
    if user_tier in discounts:
        return price * (1 - discounts[user_tier])
    return price


def validate_email(email: str) -> bool:
    """Check if email looks valid.

    >>> validate_email("user@example.com")
    True
    >>> validate_email("notanemail")
    False
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))
