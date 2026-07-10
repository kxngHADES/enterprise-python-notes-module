"""
Shared fixtures (conftest.py) — automatically available to all
test files in this directory without explicit import.
"""
import pytest
from models import User, Bug


@pytest.fixture
def shared_user():
    """A User fixture available to all test files."""
    return User(
        username='admin',
        email='admin@bugzot.com',
        password='Admin123!',
    )


@pytest.fixture(scope='session')
def session_resource():
    """Fixture that lives for the entire test session.

    Useful for expensive setup like database connections.
    """
    print("\n[SESSION] Setting up expensive resource...")
    resource = {"type": "database", "connected": True}
    yield resource
    print("\n[SESSION] Tearing down expensive resource...")
    resource["connected"] = False


@pytest.fixture
def temp_dir(tmp_path):
    """Create a temporary directory for file-based tests.

    Uses pytest's built-in tmp_path fixture.
    """
    d = tmp_path / "test_data"
    d.mkdir()
    return d
