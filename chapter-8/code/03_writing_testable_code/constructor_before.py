"""
BEFORE: Constructor does real work (SMTP connection).

Problem: Every instantiation connects to a real SMTP server.
Tests are slow, require network access, and fail if the server is down.
"""
import smtplib


class EmailService:
    """Email service that connects to SMTP in the constructor."""

    def __init__(self):
        """Constructor does REAL WORK — connects to SMTP server."""
        self.server = smtplib.SMTP("smtp.example.com", 587, timeout=5)
        self.server.starttls()
        self.server.login("bot@example.com", "password")
        self.connected = True
        self.sent_count = 0

    def send(self, to: str, subject: str, body: str):
        """Send an email."""
        if not self.connected:
            raise RuntimeError("Cannot send: not connected")
        message = f"Subject: {subject}\n\n{body}"
        self.server.sendmail("bot@example.com", [to], message)
        self.sent_count += 1

    def disconnect(self):
        """Close the connection."""
        if self.connected:
            self.server.quit()
            self.connected = False


if __name__ == "__main__":
    # THIS WILL FAIL without a real SMTP server running!
    print("This will fail unless you have an SMTP server at smtp.example.com:587")
    # service = EmailService()
    # service.send("user@example.com", "Hello", "Body")
    # service.disconnect()
