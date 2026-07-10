"""
Functional tests for the index route.

AFTER: Tests for the '/' API endpoint using Flask test client.

Run with: pytest tests/test_index.py -v
"""
import pytest


class TestIndexRoute:
    """Tests for the index route GET /."""

    def test_index_returns_200(self, test_client):
        """GET / should return HTTP 200 OK."""
        resp = test_client.get('/')
        assert resp.status_code == 200

    def test_index_returns_json(self, test_client):
        """GET / should return JSON content type."""
        resp = test_client.get('/')
        assert resp.content_type == 'application/json'

    def test_index_has_welcome_message(self, test_client):
        """GET / should contain the welcome message."""
        resp = test_client.get('/')
        data = resp.get_json()
        assert data is not None
        assert 'message' in data
        assert data['message'] == 'Welcome to BugZot!'

    def test_index_no_other_keys(self, test_client):
        """GET / should only have 'message' in response."""
        resp = test_client.get('/')
        data = resp.get_json()
        assert set(data.keys()) == {'message'}

    def test_index_post_not_allowed(self, test_client):
        """POST / should return 405 Method Not Allowed."""
        resp = test_client.post('/')
        assert resp.status_code == 405
