"""
BEFORE: Helper functions with no tests.
"""
import re


def strip_password(password: str) -> str:
    """Strip whitespace from a password string."""
    return password.strip()


def validate_password_strength(password: str) -> bool:
    """Check if password meets minimum strength requirements.

    Rules:
    - At least 8 characters
    - At least one uppercase letter
    - At least one digit
    """
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    return True


def hash_password(password: str, salt: bytes) -> str:
    """Hash a password with PBKDF2."""
    import hashlib
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 10000
    ).hex()
