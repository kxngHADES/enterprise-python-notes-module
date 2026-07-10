"""
Tests comparing constructor with real work vs dependency injection.

Run with: pytest test_constructor.py -v
"""
import pytest
from unittest.mock import MagicMock
from constructor_after import EmailService


class TestConstructorBefore:
    """Testing the BEFORE version is painful."""

    def test_requires_real_smtp_server(self):
        """
        Testing EmailService requires a real SMTP server.
        This test would be slow, flaky, and depend on network.
        """
        import constructor_before as cb

        # We can't even instantiate it without an SMTP server!
        # This will hang/timeout if no server is reachable:
        with pytest.raises(Exception):
            # Will fail because smtp.example.com doesn't exist
            service = cb.EmailService()

    def test_hacky_workaround(self):
        """
        Workaround: mock smtplib at module level before import.
        This is fragile and requires import manipulation.
        """
        import smtplib
        original = smtplib.SMTP

        class FakeSMTP:
            def __init__(self, *args, **kwargs): pass
            def starttls(self): pass
            def login(self, *args): pass
            def quit(self): pass
            def __enter__(self): return self
            def __exit__(self, *args): pass

        smtplib.SMTP = FakeSMTP  # type: ignore
        try:
            # Reload the module to pick up the mock
            import importlib
            import constructor_before as cb
            importlib.reload(cb)
            service = cb.EmailService()
            assert service.connected is True
        finally:
            smtplib.SMTP = original  # Restore


class TestConstructorAfter:
    """Testing the AFTER version is trivial."""

    def test_instantiation_is_instant(self):
        """Constructor does no work — instantiation is instant."""
        mock_server = MagicMock()
        service = EmailService(mock_server)
        assert service.sent_count == 0

    def test_send_calls_server(self):
        """send() delegates to the injected server."""
        mock_server = MagicMock()
        service = EmailService(mock_server)

        service.send("user@test.com", "Hello", "Body")

        mock_server.sendmail.assert_called_once_with(
            "bot@example.com",
            ["user@test.com"],
            "Subject: Hello\n\nBody",
        )

    def test_send_increments_counter(self):
        """send() should track how many emails were sent."""
        mock_server = MagicMock()
        service = EmailService(mock_server)

        service.send("a@t.com", "S1", "B1")
        service.send("b@t.com", "S2", "B2")
        service.send("c@t.com", "S3", "B3")

        assert service.sent_count == 3

    def test_send_with_empty_body(self):
        """Edge case: empty body should still work."""
        mock_server = MagicMock()
        service = EmailService(mock_server)

        service.send("user@test.com", "Empty", "")

        mock_server.sendmail.assert_called_once()

    def test_multiple_services_independent(self):
        """Each service instance has its own state."""
        mock1 = MagicMock()
        mock2 = MagicMock()
        service1 = EmailService(mock1)
        service2 = EmailService(mock2)

        service1.send("a@t.com", "S1", "B1")
        service1.send("b@t.com", "S2", "B2")
        service2.send("c@t.com", "S3", "B3")

        assert service1.sent_count == 2
        assert service2.sent_count == 1
