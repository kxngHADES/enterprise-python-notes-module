import hashlib

def encrypt_password(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 100000
    ).hex()

if __name__ == '__main__':
    salt = b'\x00' * 8
    for _ in range(100):
        encrypt_password("test_password", salt)
