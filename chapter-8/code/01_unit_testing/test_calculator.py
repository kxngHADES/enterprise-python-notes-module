"""
AFTER: Unit tests using pytest with edge cases.

Run with: pytest test_calculator.py -v
"""
import pytest
from calculator import calculate_discount, validate_email


class TestCalculateDiscount:
    """Unit tests for calculate_discount — isolated, no dependencies."""

    def test_gold_tier_discount(self):
        """Gold tier gets 20% off."""
        assert calculate_discount(100, "gold") == 80.0

    def test_silver_tier_discount(self):
        """Silver tier gets 10% off."""
        assert calculate_discount(100, "silver") == 90.0

    def test_bronze_tier_discount(self):
        """Bronze tier gets 5% off."""
        assert calculate_discount(100, "bronze") == 95.0

    def test_unknown_tier_no_discount(self):
        """Unknown tier gets no discount — full price returned."""
        assert calculate_discount(100, "platinum") == 100.0

    def test_zero_price(self):
        """Zero price should return zero regardless of tier."""
        assert calculate_discount(0, "gold") == 0.0

    def test_negative_price(self):
        """Negative price — edge case, should this be allowed?"""
        result = calculate_discount(-50, "gold")
        assert result == -40.0  # Current behavior, might be a bug


class TestValidateEmail:
    """Unit tests for validate_email."""

    def test_valid_email(self):
        """Standard valid email."""
        assert validate_email("user@example.com") == True

    def test_valid_email_with_dots(self):
        """Email with dots in local part."""
        assert validate_email("first.last@example.com") == True

    def test_missing_at_symbol(self):
        """Email without @ should be invalid."""
        assert validate_email("userexample.com") == False

    def test_missing_domain(self):
        """Email without proper domain should be invalid."""
        assert validate_email("user@.com") == False

    def test_multiple_at_symbols(self):
        """Email with multiple @ should be invalid."""
        assert validate_email("user@domain@example.com") == False

    def test_empty_string(self):
        """Empty string should be invalid."""
        assert validate_email("") == False

    def test_email_with_special_chars(self):
        """Email with allowed special characters."""
        assert validate_email("user+tag@example.com") == True


class TestEdgeCases:
    """Additional edge cases."""

    def test_none_price(self):
        """What happens with None input?"""
        with pytest.raises(TypeError):
            calculate_discount(None, "gold")  # type: ignore

    def test_case_sensitive_tier(self):
        """Should tier be case-insensitive?"""
        result = calculate_discount(100, "Gold")  # Capital G
        assert result == 100.0  # No discount — case mismatch!
        # This might be a bug — should "Gold" == "gold"?
