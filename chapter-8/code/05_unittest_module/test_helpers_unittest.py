"""
AFTER: Unit tests written with Python's built-in unittest module.

Run with:
    python test_helpers_unittest.py -v
    python -m unittest test_helpers_unittest -v
"""
import unittest
from helpers import strip_password, validate_password_strength, hash_password


class TestStripPassword(unittest.TestCase):
    """Tests for strip_password."""

    def test_strip_whitespace(self):
        """Whitespace should be stripped from both ends."""
        self.assertEqual(strip_password(' saurabh '), 'saurabh')

    def test_no_whitespace(self):
        """Password without whitespace should be unchanged."""
        self.assertEqual(strip_password('saurabh'), 'saurabh')

    def test_all_whitespace(self):
        """String with only whitespace should become empty."""
        self.assertEqual(strip_password('   '), '')

    def test_empty_string(self):
        """Empty string should remain empty."""
        self.assertEqual(strip_password(''), '')

    def test_tabs_and_newlines(self):
        """Tabs and newlines should also be stripped."""
        self.assertEqual(strip_password('\tpassword\n'), 'password')


class TestValidatePasswordStrength(unittest.TestCase):
    """Tests for validate_password_strength."""

    def test_valid_password(self):
        """Password meeting all criteria should pass."""
        self.assertTrue(validate_password_strength('Abcdefg1'))

    def test_too_short(self):
        """Password shorter than 8 characters should fail."""
        self.assertFalse(validate_password_strength('Ab1'))

    def test_no_uppercase(self):
        """Password without uppercase letter should fail."""
        self.assertFalse(validate_password_strength('abcdefgh1'))

    def test_no_digit(self):
        """Password without digit should fail."""
        self.assertFalse(validate_password_strength('Abcdefghi'))

    def test_exactly_8_chars_with_requirements(self):
        """Minimum valid password (8 chars, uppercase, digit)."""
        self.assertTrue(validate_password_strength('Abcdef12'))

    def test_empty_password(self):
        """Empty password should fail."""
        self.assertFalse(validate_password_strength(''))

    def test_unicode_password(self):
        """Unicode characters should not break validation."""
        self.assertTrue(validate_password_strength('Passwörd1'))

    def test_all_uppercase_no_digit(self):
        """Uppercase without digit should fail."""
        self.assertFalse(validate_password_strength('ABCDEFGH'))


class TestHashPassword(unittest.TestCase):
    """Tests for hash_password (deterministic version)."""

    def test_deterministic_hash(self):
        """Same password + salt should produce same hash."""
        salt = b'\x00\x01\x02\x03\x04\x05\x06\x07'
        hash1 = hash_password('hello', salt)
        hash2 = hash_password('hello', salt)
        self.assertEqual(hash1, hash2)

    def test_different_salt_different_hash(self):
        """Different salt should produce different hash."""
        hash1 = hash_password('hello', b'\x00' * 8)
        hash2 = hash_password('hello', b'\xff' * 8)
        self.assertNotEqual(hash1, hash2)

    def test_hash_is_hex_string(self):
        """Hash should be a hexadecimal string."""
        salt = b'\x00\x01\x02\x03\x04\x05\x06\x07'
        result = hash_password('hello', salt)
        self.assertIsInstance(result, str)
        # All characters should be hex digits
        self.assertTrue(all(c in '0123456789abcdef' for c in result))


class TestSetUpTearDown(unittest.TestCase):
    """Demonstrates setUp and tearDown fixtures."""

    def setUp(self):
        """Run before EACH test method."""
        self.test_salt = b'\xaa\xbb\xcc\xdd\xee\xff\x00\x11'
        self.test_passwords = ['Secure1Ab', 'Weak', 'NoDigitAa1', 'noupper1A']

    def tearDown(self):
        """Run after EACH test method (cleanup)."""
        self.test_salt = None
        self.test_passwords = None

    def test_first_password(self):
        result = hash_password(self.test_passwords[0], self.test_salt)
        self.assertIsInstance(result, str)
        self.assertEqual(len(result), 64)  # SHA-256 hex is 64 chars

    def test_validate_all(self):
        results = [
            validate_password_strength(pwd)
            for pwd in self.test_passwords
        ]
        self.assertEqual(results, [True, False, True, True])


if __name__ == '__main__':
    unittest.main()
