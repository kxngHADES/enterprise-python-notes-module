"""
Tests demonstrating the difference between non-deterministic and
deterministic code.

Run with: pytest test_encrypt_password.py -v
"""
import secrets
import pytest
from encrypt_password_after import encrypt_password, generate_salt


class TestEncryptPasswordBefore:
    """
    Testing the BEFORE version is nearly impossible because
    of non-determinism. This class shows what you'd have to do.
    """

    def test_cannot_test_deterministically(self):
        """
        The BEFORE version generates a random salt internally,
        so we can't predict the output. We'd need to override
        secrets.token_bytes, which is hacky and fragile.
        """
        # We won't even try — that's the point!
        pass

    def test_workaround_mock_random(self):
        """
        Workaround: mock secrets.token_bytes to return a fixed value.
        This is possible but adds complexity and makes tests brittle.
        """
        import encrypt_password_before as epb
        original = secrets.token_bytes
        try:
            secrets.token_bytes = lambda n: b'\x00' * n  # type: ignore
            result = epb.encrypt_password("test")
            assert isinstance(result, tuple)
            assert len(result) == 2
            assert isinstance(result[0], str)  # hash is a string
            assert isinstance(result[1], bytes)  # salt is bytes
        finally:
            secrets.token_bytes = original  # Restore


class TestEncryptPasswordAfter:
    """
    Testing the AFTER version is straightforward because the
    function is deterministic — same inputs → same output.
    """

    def test_deterministic_hash(self):
        """Same password + salt always produces the same hash."""
        salt = b'\x00\x01\x02\x03\x04\x05\x06\x07'
        hash1 = encrypt_password("hello", salt)
        hash2 = encrypt_password("hello", salt)
        assert hash1 == hash2

    def test_different_salt_different_hash(self):
        """Different salt should produce different hash."""
        salt1 = b'\x00\x00\x00\x00\x00\x00\x00\x00'
        salt2 = b'\xff\xff\xff\xff\xff\xff\xff\xff'
        hash1 = encrypt_password("hello", salt1)
        hash2 = encrypt_password("hello", salt2)
        assert hash1 != hash2

    def test_different_password_different_hash(self):
        """Different password should produce different hash."""
        salt = b'\x00\x01\x02\x03\x04\x05\x06\x07'
        hash1 = encrypt_password("hello", salt)
        hash2 = encrypt_password("world", salt)
        assert hash1 != hash2

    def test_known_hash_value(self):
        """Known inputs produce an expected hash value."""
        salt = b'\x00\x01\x02\x03\x04\x05\x06\x07'
        result = encrypt_password("hello", salt)
        expected = "5cd7d65ca5f3f3b5d2f459b917184b251155c97000c1d7c5f0a72de09a469a62"
        assert result == expected

    def test_empty_password(self):
        """Edge case: empty password should still produce a hash."""
        salt = b'\x00\x01\x02\x03\x04\x05\x06\x07'
        result = encrypt_password("", salt)
        assert len(result) > 0
        assert isinstance(result, str)

    def test_generate_salt_produces_bytes(self):
        """Salt generator should produce bytes of correct length."""
        salt = generate_salt(8)
        assert isinstance(salt, bytes)
        assert len(salt) == 8

    def test_generate_salt_variable_length(self):
        """Salt generator should handle different lengths."""
        salt = generate_salt(16)
        assert len(salt) == 16

    def test_generate_salt_different_each_time(self):
        """Each salt should be (likely) different."""
        salt1 = generate_salt()
        salt2 = generate_salt()
        assert salt1 != salt2  # Extremely unlikely to collide
