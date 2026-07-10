"""
AFTER: Unit tests written with pytest — procedural style.

Run with: pytest test_models.py -v
"""
import pytest
from models import User, Bug


# ── Fixtures ──────────────────────────────────────────────

@pytest.fixture(scope='module')
def sample_user():
    """Fixture: create a User once per module.

    scope='module' means this fixture is created once and
    shared across all tests in this file.
    """
    user = User(
        username='joe',
        email='joe@gmail.com',
        password='Hello123',
    )
    return user


@pytest.fixture
def sample_bug():
    """Fixture: create a Bug for each test.

    scope='function' (default) means each test gets a fresh Bug.
    """
    return Bug(
        title='Login fails on Safari',
        description='Users cannot log in using Safari browser',
        severity='high',
        reporter='joe',
    )


# ── Tests ─────────────────────────────────────────────────

def test_user_creation(sample_user):
    """Test that User attributes are set correctly."""
    assert sample_user.email == 'joe@gmail.com'
    assert sample_user.username == 'joe'
    assert sample_user.password == 'Hello123'


def test_user_has_id_none_by_default(sample_user):
    """New user should not have an ID assigned yet."""
    assert sample_user.id is None


def test_user_has_created_at_timestamp(sample_user):
    """New user should have a created_at timestamp."""
    assert sample_user.created_at is not None
    # created_at should be a datetime
    from datetime import datetime
    assert isinstance(sample_user.created_at, datetime)


def test_bug_creation(sample_bug):
    """Test that Bug attributes are set correctly."""
    assert sample_bug.title == 'Login fails on Safari'
    assert sample_bug.severity == 'high'
    assert sample_bug.reporter == 'joe'
    assert sample_bug.status == 'open'  # Default status


def test_bug_default_status(sample_bug):
    """New bug should have 'open' as default status."""
    assert sample_bug.status == 'open'


def test_bug_severity_values():
    """Bug severity should be one of the valid values."""
    valid = {'low', 'medium', 'high', 'critical'}
    for sev in valid:
        bug = Bug(
            title=f'{sev} issue',
            description='Test',
            severity=sev,
            reporter='alice',
        )
        assert bug.severity in valid


def test_multiple_users_independent():
    """Each User instance should be independent."""
    user1 = User(username='alice', email='alice@test.com', password='Pass1234')
    user2 = User(username='bob', email='bob@test.com', password='Pass5678')
    assert user1.username != user2.username
    assert user1.email != user2.email


@pytest.mark.parametrize('severity', ['low', 'medium', 'high', 'critical'])
def test_all_severity_levels(severity):
    """Parametrized test: run the same test with different inputs."""
    bug = Bug(title='Test', description='Test', severity=severity, reporter='test')
    assert bug.severity == severity
    assert bug.status == 'open'


@pytest.mark.parametrize('username,email,expected_len', [
    ('a', 'a@b.com', 1),
    ('abc', 'abc@test.com', 3),
        ('very_long_username_here', 'long@test.com', 23),
])
def test_username_lengths(username, email, expected_len):
    """Parametrized test: multiple scenarios for username length."""
    user = User(username=username, email=email, password='Pass1234')
    assert len(user.username) == expected_len
