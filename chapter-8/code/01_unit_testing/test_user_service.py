"""
AFTER: Unit tests using mock to isolate from external dependencies.

Note: These tests have issues because user_service.fetch_user_data
uses a file-based approach rather than a proper API. In a real app,
you would mock requests.get().

Run with: pytest test_user_service.py -v
"""
from unittest.mock import patch, MagicMock
import pytest
from user_service import send_welcome_email, fetch_user_data


class TestSendWelcomeEmail:
    """Tests for send_welcome_email with mocked SMTP."""

    def test_successful_email_send(self):
        """Email sent successfully — should return True."""
        with patch("smtplib.SMTP") as mock_smtp:
            # Configure the mock context manager
            mock_instance = MagicMock()
            mock_smtp.return_value.__enter__.return_value = mock_instance

            result = send_welcome_email("user@example.com")

            assert result is True
            # Verify SMTP was called with correct args
            mock_smtp.assert_called_once_with("smtp.example.com", 587, timeout=5)

    def test_email_send_failure(self):
        """SMTP fails — should return False gracefully."""
        with patch("smtplib.SMTP") as mock_smtp:
            mock_instance = MagicMock()
            mock_smtp.return_value.__enter__.return_value = mock_instance
            mock_instance.sendmail.side_effect = Exception("Connection refused")

            result = send_welcome_email("user@example.com")

            assert result is False  # Graceful failure, no crash

    def test_email_send_with_invalid_email(self):
        """Invalid email — mock will handle it; real SMTP might not."""
        with patch("smtplib.SMTP") as mock_smtp:
            mock_instance = MagicMock()
            mock_smtp.return_value.__enter__.return_value = mock_instance

            # Even with an invalid email, our mock won't validate it
            result = send_welcome_email("not-an-email")

            assert result is True  # Mock doesn't validate — unit test limitation


class TestFetchUserData:
    """Tests for fetch_user_data."""

    def test_fetch_existing_user(self):
        """Fetch data for a user that exists."""
        # This test uses the actual users.json file — more of an integration test
        result = fetch_user_data(1)
        assert result is not None
        assert "name" in result
        assert "email" in result

    def test_fetch_nonexistent_user(self):
        """Fetch data for a user that doesn't exist."""
        result = fetch_user_data(999)
        assert result is None
