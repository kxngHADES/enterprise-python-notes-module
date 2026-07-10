"""
AFTER: Constructor only stores dependencies — no real work.

Changes:
1. Constructor accepts an SMTP client (or anything that matches the protocol)
2. No real work happens in __init__ — instantiation is instant
3. Tests can pass a mock SMTP client
"""
from typing import Protocol


class SmtpClient(Protocol):
    """Protocol for SMTP clients — allows easy mocking."""

    def sendmail(self, from_addr: str, to_addrs: list[str],
                 msg: str) -> dict: ...


class EmailService:
    """Email service with dependency injection in constructor."""

    def __init__(self, server: SmtpClient):
        """
        Constructor only stores the dependency — NO real work!

        This makes instantiation instant and testable.
        """
        self.server = server
        self.sent_count = 0

    def send(self, to: str, subject: str, body: str):
        """Send an email using the injected server."""
        message = f"Subject: {subject}\n\n{body}"
        self.server.sendmail("bot@example.com", [to], message)
        self.sent_count += 1


# Production setup — use real SMTP
def create_production_email_service() -> EmailService:
    """Factory function — the real work happens here, not in the constructor."""
    import smtplib
    server = smtplib.SMTP("smtp.example.com", 587, timeout=5)
    server.starttls()
    server.login("bot@example.com", "password")
    return EmailService(server)
