"""
Shared fixtures for API benchmark tests.
"""
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import app as bugzot


@pytest.fixture(scope='module')
def test_client():
    """Module-scoped Flask test client with temp database."""
    db_fd, db_path = tempfile.mkstemp(suffix='.db')

    bugzot.app.config['TESTING'] = True
    bugzot.app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    bugzot.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    client = bugzot.app.test_client()

    with bugzot.app.app_context():
        bugzot.db.create_all()

    yield client

    with bugzot.app.app_context():
        bugzot.db.drop_all()
    os.close(db_fd)
    if os.path.exists(db_path):
        os.unlink(db_path)
