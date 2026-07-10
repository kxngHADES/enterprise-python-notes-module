"""
API benchmarks: measure Flask endpoint performance with pytest-benchmark.

Each benchmark uses unique data per call to avoid UNIQUE constraint
violations from repeated runs.

Run with:
    pip install pytest pytest-benchmark flask flask-sqlalchemy
    pytest tests/test_api_benchmark.py -v
"""
import pytest


class TestIndexBenchmark:
    """Benchmark the index API endpoint."""

    def test_index_response_time(self, test_client, benchmark):
        """Measure GET / response time."""
        resp = benchmark(test_client.get, "/")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['message'] == 'Welcome to BugZot!'


class TestCreateUserBenchmark:
    """Benchmark user creation endpoint."""

    def test_create_user_unique_each_call(self, test_client, benchmark):
        """Each benchmark iteration uses a unique email to avoid 409s."""
        counter = [0]

        def _create():
            counter[0] += 1
            return test_client.post('/users', json={
                'username': f'bench_user_{counter[0]}',
                'email': f'bench_user_{counter[0]}@test.com',
            })

        resp = benchmark(_create)
        assert resp.status_code == 201
        data = resp.get_json()
        assert 'username' in data


class TestCombinedBenchmark:
    """Mix different endpoint benchmarks in one run."""

    def test_index_then_create(self, test_client, benchmark):
        """Hitting index endpoint — measures realistic usage."""
        resp = benchmark(test_client.get, "/")
        assert resp.status_code == 200

    def test_create_user_assert_and_benchmark(self, test_client, benchmark):
        """Assert correctness AND measure performance in one test."""
        counter = [0]

        def _create():
            counter[0] += 1
            return test_client.post('/users', json={
                'username': f'assert_user_{counter[0]}',
                'email': f'assert_user_{counter[0]}@test.com',
            })

        resp = benchmark(_create)
        assert resp.status_code == 201
