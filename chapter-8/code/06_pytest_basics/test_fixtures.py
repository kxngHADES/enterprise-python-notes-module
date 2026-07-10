"""
Tests demonstrating pytest fixture features.

Run with: pytest test_fixtures.py -v
"""
import os
import pytest
from models import User


# Module-level fixtures for scope demonstration

@pytest.fixture
def counter():
    """Function-scoped: created fresh for each test."""
    return {'count': 0}

_counter_data = {'count': 0}


@pytest.fixture(scope='class')
def class_counter():
    """Class-scoped: shared across tests within a class.

    Uses module-level dict to persist state across test instances.
    """
    global _counter_data
    _counter_data['count'] = 0
    yield _counter_data


class TestFixtureBasics:
    """Demonstrates different fixture scopes and behaviors."""

    def test_shared_user_from_conftest(self, shared_user):
        """Fixture from conftest.py is auto-available."""
        assert shared_user.username == 'admin'
        assert shared_user.email == 'admin@bugzot.com'

    def test_session_resource(self, session_resource):
        """Session-scoped fixture shared across tests."""
        assert session_resource['connected'] is True

    def test_temp_dir_creation(self, temp_dir):
        """tmp_path fixture creates an isolated temp directory."""
        assert temp_dir.exists()
        assert temp_dir.is_dir()

        # Write a file in the temp directory
        test_file = temp_dir / "test.txt"
        test_file.write_text("Hello, pytest!")
        assert test_file.read_text() == "Hello, pytest!"

    def test_temp_dir_isolation(self, temp_dir):
        """
        Each test gets its OWN temp_dir — no interference.

        The file from test_temp_dir_creation() does not exist here.
        """
        assert temp_dir.exists()
        # The file created in the previous test doesn't exist here
        test_file = temp_dir / "test.txt"
        assert not test_file.exists()


class TestFixtureScopes:
    """
    Demonstrates fixture scopes and isolation.

    class_counter is class-scoped: shared across all tests in this class.
    counter is function-scoped: each test gets a fresh one.
    """

    def test_counter_starts_at_zero(self, counter):
        assert counter['count'] == 0

    def test_counter_is_fresh(self, counter):
        """
        Even though test_counter_starts_at_zero incremented
        its counter, this test gets a NEW counter because
        scope='function'.
        """
        assert counter['count'] == 0  # Fresh!
        counter['count'] += 1

    def test_counter_again_fresh(self, counter):
        """And yet another fresh counter."""
        assert counter['count'] == 0

    def test_class_counter_increments(self, class_counter):
        """
        Class-scoped: shared across tests in this class.
        This test sees changes from previous tests.
        """
        assert class_counter['count'] == 0
        class_counter['count'] += 1

    def test_class_counter_sees_change(self, class_counter):
        """Same class_counter instance — sees the increment."""
        assert class_counter['count'] == 1  # Incremented above!


class TestBuiltinFixtures:
    """Demonstrates pytest's built-in fixtures."""

    def test_capsys(self, capsys):
        """capsys captures stdout/stderr."""
        print("Hello stdout!")
        print("Hello stderr!", file=__import__('sys').stderr)
        captured = capsys.readouterr()
        assert captured.out == "Hello stdout!\n"
        assert captured.err == "Hello stderr!\n"

    def test_monkeypatch(self, monkeypatch):
        """monkeypatch modifies objects temporarily."""
        # Temporarily change os.getcwd
        monkeypatch.setattr(os, 'getcwd', lambda: '/fake/dir')
        assert os.getcwd() == '/fake/dir'

    def test_tmp_path_is_unique(self, tmp_path):
        """Each test call gets a unique tmp_path."""
        path = tmp_path / "unique_file.txt"
        path.write_text("Unique content")
        assert path.exists()

    def test_tmp_path_factory(self, tmp_path_factory):
        """tmp_path_factory creates temp dirs without scope limits."""
        path = tmp_path_factory.mktemp("custom")
        assert path.exists()
        assert path.is_dir()
