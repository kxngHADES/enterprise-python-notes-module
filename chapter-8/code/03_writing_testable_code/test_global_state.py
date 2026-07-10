"""
Tests comparing global state vs dependency injection.

Run with: pytest test_global_state.py -v
"""
import pytest
from global_state_after import Config, UserRepository, send_notification


class TestGlobalStateBefore:
    """Testing the BEFORE version is problematic."""

    def test_requires_modifying_global(self):
        """
        To test with a different database URL, we'd need to
        modify the global_state_before module, which affects
        ALL other tests running in the same process.
        """
        import global_state_before as gsb

        # This is bad — changes the module for everyone!
        original_url = gsb.DATABASE_URL
        gsb.DATABASE_URL = "localhost:5433"
        try:
            repo = gsb.UserRepository()
            users = repo.fetch_all()
            assert len(users) > 0
        finally:
            gsb.DATABASE_URL = original_url  # Restore (hope nothing else broke it)


class TestGlobalStateAfter:
    """Testing the AFTER version is clean and isolated."""

    def test_with_default_config(self):
        """Default config works with production-like settings."""
        config = Config()
        repo = UserRepository(config)
        users = repo.fetch_all()
        assert len(users) > 0

    def test_with_test_database(self):
        """Easy to use a different database for testing."""
        config = Config(
            database_url="localhost:5433",
            api_key="test-key",
            debug_mode=True,
        )
        repo = UserRepository(config)
        users = repo.fetch_all()
        assert len(users) > 0

    def test_multiple_repos_different_configs(self):
        """
        Two repos can coexist with different configs —
        impossible with global state!
        """
        prod_config = Config(database_url="prod:5432")
        test_config = Config(database_url="test:5433", debug_mode=True)

        prod_repo = UserRepository(prod_config)
        test_repo = UserRepository(test_config)

        assert prod_repo.config.database_url != test_repo.config.database_url

    def test_debug_mode_only_affects_that_instance(self):
        """Debug mode is scoped to the config object."""
        config = Config(debug_mode=True)
        repo = UserRepository(config)
        assert repo.config.debug_mode is True

    def test_send_notification_with_test_config(self):
        """send_notification can be tested with test API key."""
        config = Config(api_key="test-key-abc123")
        result = send_notification("test@test.com", "Hello", config)
        assert result is True  # No real API call, just logic
