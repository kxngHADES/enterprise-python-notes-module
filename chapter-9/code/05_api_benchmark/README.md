# API Benchmarking with pytest-benchmark + Flask

## Files

| File | Purpose |
|---|---|
| `app.py` | Simple Flask API (BugZot) to benchmark |
| `tests/conftest.py` | Shared `test_client` fixture with temp database |
| `tests/test_api_benchmark.py` | API benchmarks using `benchmark` fixture |

## How to run

```bash
pip install pytest pytest-benchmark flask flask-sqlalchemy

# Run all API benchmarks
pytest tests/test_api_benchmark.py -v

# Run a specific class
pytest tests/test_api_benchmark.py::TestCreateUserBenchmark -v

# Run with shorter timeout for quick check
pytest tests/test_api_benchmark.py -v --benchmark-min-time=0.01
```

## What demonstrates

| Test | What it measures |
|---|---|
| `test_index_response_time` | GET / — simplest endpoint |
| `test_create_user` | POST /users — with database write |
| `test_create_user_unique_each_call` | POST /users with unique data per call |
| `test_index_then_create` | Multiple endpoints in one benchmark |
| `test_bulk_create` | Creating 1, 10, 100 users sequentially |

## Key technique: mixing assertion + benchmark

```python
def test_index_response_time(test_client, benchmark):
    resp = benchmark(test_client.get, "/")
    assert resp.status_code == 200       # ← correctness check
    assert resp.get_json()['message'] == 'Welcome to BugZot!'  # ← content check
```

For POST endpoints with unique data requirements, use a closure with a counter:

```python
counter = [0]
def _create():
    counter[0] += 1
    return test_client.post('/users', json={
        'username': f'user_{counter[0]}',
        'email': f'user_{counter[0]}@test.com',
    })
resp = benchmark(_create)
```

## Key takeaway

pytest-benchmark integrates seamlessly with Flask's test client. You can
benchmark API endpoints and validate correctness in the same test. This
makes it easy to catch both functional regressions AND performance
regressions in CI.
