"""
AFTER: Single responsibility + deterministic.

Changes made:
1. encrypt_password() only hashes — one responsibility
2. Salt is passed as parameter — deterministic output for given inputs
3. generate_salt() is a separate function with its own single responsibility
"""
import hashlib
import secrets


def encrypt_password(password: str, salt: bytes) -> str:
    """Encrypt the provided password with the given salt.

    Keyword arguments:
    password -- The password to be encrypted
    salt     -- The salt to use for padding

    Returns:
    str -- The hex-encoded password hash

    Deterministic: same (password, salt) → same hash every time.
    """
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 10000
    ).hex()


def generate_salt(length: int = 8) -> bytes:
    """Generate a random salt.

    Separate function with a single responsibility.
    """
    return secrets.token_bytes(length)


if __name__ == "__main__":
    # Now deterministic — same inputs always produce same output
    salt = b'\x00\x01\x02\x03\x04\x05\x06\x07'
    result1 = encrypt_password("hello123", salt)
    result2 = encrypt_password("hello123", salt)
    print(f"Call 1 hash: {result1}")
    print(f"Call 2 hash: {result2}")
    print(f"Same input? {result1 == result2}")
    # Output: Same input? True  ← Deterministic!
