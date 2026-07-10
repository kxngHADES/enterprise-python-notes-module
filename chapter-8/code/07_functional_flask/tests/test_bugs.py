"""
Functional tests for bug API endpoints.

AFTER: Tests for GET/POST /bugs.

Each test uses unique data to avoid collisions within
the module-scoped database.

Run with: pytest tests/test_bugs.py -v
"""
import pytest


class TestGetBugs:
    """Tests for GET /bugs."""

    def test_get_bugs_empty(self, test_client):
        """GET /bugs with no bugs should return empty list."""
        resp = test_client.get('/bugs')
        assert resp.status_code == 200
        assert resp.get_json() == []


class TestCreateBug:
    """Tests for POST /bugs."""

    def test_create_bug_returns_201(self, test_client):
        """POST /bugs with valid data should return 201."""
        resp = test_client.post('/bugs', json={
            'title': 'Login fails',
            'description': 'Users cannot log in',
            'severity': 'high',
            'reporter': 'alice',
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert data['title'] == 'Login fails'
        assert data['severity'] == 'high'
        assert data['status'] == 'open'
        assert 'id' in data

    def test_create_bug_missing_title(self, test_client):
        """POST /bugs without title should return 400."""
        resp = test_client.post('/bugs', json={
            'description': 'test',
            'severity': 'low',
            'reporter': 'joe',
        })
        assert resp.status_code == 400

    def test_create_bug_invalid_severity(self, test_client):
        """POST /bugs with invalid severity should return 400."""
        resp = test_client.post('/bugs', json={
            'title': 'Test',
            'description': 'Test',
            'severity': 'extreme',
            'reporter': 'joe',
        })
        assert resp.status_code == 400

    @pytest.mark.parametrize('severity', ['low', 'medium', 'high', 'critical'])
    def test_create_bug_valid_severities(self, test_client, severity):
        """POST /bugs should accept all valid severity levels."""
        resp = test_client.post('/bugs', json={
            'title': f'{severity}_bug_sev',
            'description': f'A {severity} severity bug',
            'severity': severity,
            'reporter': 'bob',
        })
        assert resp.status_code == 201
        assert resp.get_json()['severity'] == severity

    def test_create_bug_empty_body(self, test_client):
        """POST /bugs with empty body should return 400."""
        resp = test_client.post('/bugs', json={})
        assert resp.status_code == 400


class TestBugWorkflow:
    """Tests for a full bug creation and retrieval workflow."""

    def test_full_bug_lifecycle(self, test_client):
        """Report a bug, verify it appears in list."""
        bug_resp = test_client.post('/bugs', json={
            'title': 'UI glitch',
            'description': 'Button misaligned on mobile',
            'severity': 'medium',
            'reporter': 'carol',
        })
        assert bug_resp.status_code == 201
        bug_id = bug_resp.get_json()['id']

        get_resp = test_client.get('/bugs')
        bugs = get_resp.get_json()
        # There may be bugs from other test functions
        target = [b for b in bugs if b['id'] == bug_id]
        assert len(target) == 1
        assert target[0]['status'] == 'open'
