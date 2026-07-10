"""
Demonstrates mocking external dependencies in unit tests.

This module depends on an external SMTP server — unit tests should
mock this dependency so tests run fast without a real server.
"""
import smtplib
import logging

logger = logging.getLogger(__name__)


def send_welcome_email(user_email: str) -> bool:
    """Send a welcome email via SMTP.

    Returns True if the email was sent successfully, False otherwise.
    """
    try:
        with smtplib.SMTP("smtp.example.com", 587, timeout=5) as server:
            server.starttls()
            server.login("bot@example.com", "password")
            message = f"Subject: Welcome!\n\nHello {user_email}, welcome to BugZot!"
            server.sendmail("bot@example.com", [user_email], message)
        logger.info(f"Welcome email sent to {user_email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {user_email}: {e}")
        return False


def fetch_user_data(user_id: int) -> dict | None:
    """Fetch user data from a hypothetical API.

    In a real app this would call an HTTP API. In tests, we mock it.
    """
    # In production: response = requests.get(f"https://api.example.com/users/{user_id}")
    # Simulated for demo:
    import json
    import os

    data_file = os.path.join(os.path.dirname(__file__), "users.json")
    if os.path.exists(data_file):
        with open(data_file) as f:
            users = json.load(f)
        return users.get(str(user_id))
    return None
