"""
BEFORE: Single component with multiple responsibilities + non-deterministic.

Problems:
1. Does TWO things: generates salt AND hashes password
2. Non-deterministic: each call with same password produces different output
   because secrets.token_bytes() is called inside the function
"""
import secrets
import hashlib


def encrypt_password(password: str) -> tuple:
    """Encrypt the provided password.

    Keyword arguments:
    password -- The password to be encrypted

    Returns:
    Tuple[str, bytes] -- (hashed_password, salt)

    NOTE: Non-deterministic because salt is generated inside.
    Testing this is nearly impossible without special workarounds.
    """
    salt = secrets.token_bytes(8)
    passwd_hash = hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 10000
    ).hex()
    return (passwd_hash, salt)


if __name__ == "__main__":
    # Each run produces different output for the same input!
    result1 = encrypt_password("hello123")
    result2 = encrypt_password("hello123")
    print(f"Call 1 hash: {result1[0]}")
    print(f"Call 2 hash: {result2[0]}")
    print(f"Same input? {result1[0] == result2[0]}")
    # Output: Same input? False  ← Non-deterministic!
