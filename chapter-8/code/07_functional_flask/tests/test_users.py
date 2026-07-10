"""
Functional tests for user API endpoints.

AFTER: Tests for GET/POST /users and GET /users/<id>.

Each test uses unique usernames to avoid collisions within
the module-scoped database.

Run with: pytest tests/test_users.py -v
"""
import pytest


class TestGetUsers:
    """Tests for GET /users."""

    def test_get_users_empty_returns_200(self, test_client):
        """GET /users with no users should return 200 and empty list."""
        resp = test_client.get('/users')
        assert resp.status_code == 200
        assert resp.get_json() == []

    def test_get_users_after_creation(self, test_client):
        """GET /users should show created users."""
        test_client.post('/users', json={
            'username': 'alice_get',
            'email': 'alice_get@test.com',
        })
        resp = test_client.get('/users')
        data = resp.get_json()
        assert len(data) == 1
        assert data[0]['username'] == 'alice_get'

    def test_get_users_returns_json(self, test_client):
        """GET /users should return JSON."""
        resp = test_client.get('/users')
        assert resp.content_type == 'application/json'


class TestCreateUser:
    """Tests for POST /users."""

    def test_create_user_returns_201(self, test_client):
        """POST /users with valid data should return 201 Created."""
        resp = test_client.post('/users', json={
            'username': 'joe_create',
            'email': 'joe_create@test.com',
        })
        assert resp.status_code == 201

    def test_create_user_returns_user(self, test_client):
        """POST /users should return the created user."""
        resp = test_client.post('/users', json={
            'username': 'joe_return',
            'email': 'joe_return@test.com',
        })
        data = resp.get_json()
        assert data['username'] == 'joe_return'
        assert data['email'] == 'joe_return@test.com'
        assert 'id' in data

    def test_create_user_duplicate_username(self, test_client):
        """POST /users with duplicate username should return 409."""
        test_client.post('/users', json={
            'username': 'dup_user',
            'email': 'dup_user@test.com',
        })
        resp = test_client.post('/users', json={
            'username': 'dup_user',
            'email': 'other@test.com',
        })
        assert resp.status_code == 409
        assert 'error' in resp.get_json()

    def test_create_user_duplicate_email(self, test_client):
        """POST /users with duplicate email should return 409."""
        test_client.post('/users', json={
            'username': 'email_dup',
            'email': 'shared@test.com',
        })
        resp = test_client.post('/users', json={
            'username': 'email_dup2',
            'email': 'shared@test.com',
        })
        assert resp.status_code == 409

    def test_create_user_missing_username(self, test_client):
        """POST /users without username should return 400."""
        resp = test_client.post('/users', json={'email': 'missing@test.com'})
        assert resp.status_code == 400

    def test_create_user_missing_email(self, test_client):
        """POST /users without email should return 400."""
        resp = test_client.post('/users', json={'username': 'missing_email'})
        assert resp.status_code == 400

    def test_create_user_empty_body(self, test_client):
        """POST /users with empty body should return 400."""
        resp = test_client.post('/users', json={})
        assert resp.status_code == 400

    def test_create_user_non_json(self, test_client):
        """POST /users with non-JSON body should return 400."""
        resp = test_client.post('/users', data='not json',
                                content_type='text/plain')
        assert resp.status_code == 400


class TestGetUserById:
    """Tests for GET /users/<id>."""

    def test_get_existing_user(self, test_client):
        """GET /users/<id> with valid id should return the user."""
        create_resp = test_client.post('/users', json={
            'username': 'carol_get',
            'email': 'carol_get@test.com',
        })
        user_id = create_resp.get_json()['id']

        resp = test_client.get(f'/users/{user_id}')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['username'] == 'carol_get'
        assert data['id'] == user_id

    def test_get_nonexistent_user(self, test_client):
        """GET /users/<id> with invalid id should return 404."""
        resp = test_client.get('/users/9999')
        assert resp.status_code == 404
        assert 'error' in resp.get_json()
