# Functional Tests with pytest + Flask

## Files

| File | Purpose |
|---|---|
| `app.py` | BugZot Flask API (BEFORE: no tests) |
| `tests/__init__.py` | Package marker |
| `tests/conftest.py` | Shared fixtures: `test_client`, `sample_user_data`, `sample_bug_data` |
| `tests/test_index.py` | Functional tests for GET / |
| `tests/test_users.py` | Functional tests for GET/POST /users and GET /users/\<id\> |
| `tests/test_bugs.py` | Functional tests for GET/POST /bugs |

## How to run

```bash
pip install pytest flask flask-sqlalchemy

# Run all functional tests
pytest tests/ -v

# Run a specific test file
pytest tests/test_users.py -v

# Run a specific test
pytest tests/test_users.py::TestCreateUser::test_create_user_returns_201 -v
```

## Key features demonstrated

| Feature | Example |
|---|---|
| **Flask test client** | `app.test_client()` — simulates HTTP without a real server |
| **Temp database** | `tempfile.mkstemp()` — isolated SQLite DB per test run |
| **TESTING flag** | `app.config['TESTING'] = True` — disables Flask error catching |
| **Yield fixture** | Setup before `yield`, cleanup after (close + unlink temp DB) |
| **Assert status codes** | `assert resp.status_code == 201` |
| **Assert JSON response** | `data = resp.get_json()` then assert on fields |
| **Edge case tests** | Missing fields, invalid values, duplicate entries, empty body |

## What the test_client fixture does

```
@pytest.fixture(scope='module')
def test_client():
    # ┌── SETUP ──────────────────────────────┐
    db_fd, path = tempfile.mkstemp()          # Create temp DB file
    app.config['TESTING'] = True              # Disable error catching
    client = app.test_client()                # Create test client
    with app.app_context():                   # Set up app context
        db.create_all()                       # Create tables
    # └───────────────────────────────────────┘
    yield client  # ← Tests run here
    # ┌── TEARDOWN ───────────────────────────┐
    os.close(db_fd)                           # Close file descriptor
    os.unlink(path)                           # Delete temp file
    # └───────────────────────────────────────┘
```

## Key takeaway

Functional tests use real HTTP requests (via Flask's test client) and a
real database (temporary SQLite). They catch issues that unit tests miss:
incorrect status codes, wrong JSON structure, missing error handling,
and database constraint violations.
