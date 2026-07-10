# Writing Unit Tests

Python provides a rich ecosystem for writing unit tests, from the built-in
`unittest` module to powerful third-party frameworks like `pytest`. This
chapter covers both approaches and shows how to write functional tests for
web applications built with Flask.

---

## Writing Unit Tests with Python unittest

Python's built-in `unittest` module (inspired by Java's JUnit) provides a
full-featured, object-oriented testing framework.

### Key Features

| Feature | Description |
|---|---|
| **Object-oriented** | Tests are written as classes that extend `unittest.TestCase` |
| **Test fixtures** | `setUp()` / `tearDown()` methods run before/after each test |
| **Test suites** | Combine multiple test cases into a suite; results are aggregated |
| **Built-in runner** | `unittest.main()` discovers and runs tests from the command line |
| **No extra install** | Comes bundled with Python 3 — zero dependencies |

### Example: Testing a Password Helper

#### The Code to Test

```python
# helpers.py
import re

def strip_password(password: str) -> str:
    """Strip whitespace from a password string."""
    return password.strip()

def validate_password_strength(password: str) -> bool:
    """Check if password meets minimum strength requirements."""
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    return True
```

#### The Unit Test (unittest)

```python
# test_helpers_unittest.py
import unittest
from helpers import strip_password, validate_password_strength


class TestHelpers(unittest.TestCase):
    """Test case for helper functions."""

    def test_strip_password(self):
        """Whitespace should be stripped from both ends."""
        self.assertEqual(strip_password(' saurabh '), 'saurabh')

    def test_strip_password_no_whitespace(self):
        """Password without whitespace should be unchanged."""
        self.assertEqual(strip_password('saurabh'), 'saurabh')

    def test_strip_password_all_whitespace(self):
        """String with only whitespace should become empty."""
        self.assertEqual(strip_password('   '), '')

    def test_validate_password_too_short(self):
        """Password shorter than 8 chars should fail."""
        self.assertFalse(validate_password_strength('Ab1'))

    def test_validate_password_no_uppercase(self):
        """Password without uppercase should fail."""
        self.assertFalse(validate_password_strength('abcdefgh1'))

    def test_validate_password_no_digit(self):
        """Password without digit should fail."""
        self.assertFalse(validate_password_strength('Abcdefghi'))

    def test_validate_password_valid(self):
        """Valid password should pass all checks."""
        self.assertTrue(validate_password_strength('Abcdefg1'))


if __name__ == '__main__':
    unittest.main()
```

#### Running

```bash
python test_helpers_unittest.py -v

# Or using the module runner:
python -m unittest test_helpers_unittest -v
```

#### Output

```
test_strip_password (test_helpers_unittest.TestHelpers) ... ok
test_strip_password_no_whitespace ... ok
test_strip_password_all_whitespace ... ok
test_validate_password_too_short ... ok
test_validate_password_no_uppercase ... ok
test_validate_password_no_digit ... ok
test_validate_password_valid ... ok
----------------------------------------------------------------------
Ran 7 tests in 0.002s
OK
```

### Using setUp / tearDown Fixtures

When multiple tests need the same setup, use `setUp()` to avoid duplication:

```python
class TestDatabase(unittest.TestCase):
    def setUp(self):
        """Run before EVERY test — creates a fresh database."""
        self.db = Database(":memory:")
        self.db.create_tables()
        self.db.seed_test_data()

    def tearDown(self):
        """Run after EVERY test — cleans up."""
        self.db.drop_tables()
        self.db.disconnect()

    def test_find_user(self):
        user = self.db.find_user(1)
        self.assertIsNotNone(user)
        self.assertEqual(user['name'], 'Alice')

    def test_find_nonexistent_user(self):
        user = self.db.find_user(999)
        self.assertIsNone(user)
```

### Common unittest Assertions

| Method | Checks |
|---|---|
| `assertEqual(a, b)` | `a == b` |
| `assertNotEqual(a, b)` | `a != b` |
| `assertTrue(x)` | `bool(x) is True` |
| `assertFalse(x)` | `bool(x) is False` |
| `assertIsNone(x)` | `x is None` |
| `assertIsNotNone(x)` | `x is not None` |
| `assertIn(a, b)` | `a in b` |
| `assertNotIn(a, b)` | `a not in b` |
| `assertRaises(Exc, fun, *args)` | `fun(*args)` raises `Exc` |
| `assertAlmostEqual(a, b)` | `round(a-b, 7) == 0` (for floats) |

---

## Writing Unit Tests with pytest

While `unittest` is powerful, `pytest` offers several advantages that make
it the preferred choice for most Python projects.

### Why pytest?

| Feature | unittest | pytest |
|---|---|---|
| **Assertions** | `self.assertEqual(a, b)` | `assert a == b` (plain Python) |
| **Error messages** | Basic | Descriptive diff output |
| **Fixtures** | `setUp` / `tearDown` only | Scoped fixtures (function/class/module) |
| **Test style** | Forced OOP (must subclass `TestCase`) | Functions or classes — your choice |
| **Discovery** | `unittest.main()` | Automatic: `test_*.py` or `*_test.py` |
| **Plugins** | Limited | Rich ecosystem (coverage, xdist, etc.) |

### Setting Up pytest

```bash
pip install pytest       # Install the framework
mkdir -p tests/          # Optional: directory for tests
pytest tests/            # Run all tests in the directory
```

### Writing Our First Test with pytest

#### Application Model (hypothetical BugZot app)

```python
# models.py
from dataclasses import dataclass

@dataclass
class User:
    username: str
    email: str
    password: str

@dataclass
class Bug:
    title: str
    description: str
    severity: str  # 'low', 'medium', 'high', 'critical'
```

#### Test (procedural style — no class needed)

```python
# test_user_model.py
import sys
sys.path.append('.')   # Make project importable

import pytest
from models import User


@pytest.fixture(scope='module')
def create_user():
    """Fixture: creates a User object once per module."""
    user = User(username='joe', email='joe@gmail.com', password='Hello123')
    return user


def test_user_creation(create_user):
    """Test that User attributes are set correctly."""
    assert create_user.email == 'joe@gmail.com'
    assert create_user.username == 'joe'
    assert create_user.password == 'Hello123'


def test_user_default_values():
    """Test that User can be created with minimal arguments."""
    # If we had defaults, we'd test them here
    user = User(username='alice', email='alice@test.com', password='Pass1234')
    assert user.username == 'alice'
```

#### Running

```bash
pytest tests/test_user_model.py -v
```

#### Output

```
tests/test_user_model.py::test_user_creation PASSED
tests/test_user_model.py::test_user_default_values PASSED
```

### Understanding pytest Fixtures

Fixtures are the heart of pytest. They replace `setUp`/`tearDown` with
a more flexible, reusable mechanism.

#### Fixture Scopes

| Scope | Lifetime |
|---|---|
| `function` (default) | Created once per test function |
| `class` | Created once per test class |
| `module` | Created once per module |
| `session` | Created once per pytest run |

```python
import pytest

@pytest.fixture(scope='function')
def fresh_data():
    """New data for each test — isolated."""
    return {'counter': 0}

@pytest.fixture(scope='module')
def expensive_resource():
    """Created once for all tests in this module."""
    print("\n[SETUP] Connecting to database...")
    db = {"connected": True}
    yield db
    print("\n[TEARDOWN] Disconnecting from database...")
    db["connected"] = False


def test_counter_increment(fresh_data):
    fresh_data['counter'] += 1
    assert fresh_data['counter'] == 1

def test_counter_is_fresh(fresh_data):
    """Each test gets its own fresh_data — counter is 0 again."""
    assert fresh_data['counter'] == 0

def test_expensive_resource(expensive_resource):
    assert expensive_resource['connected'] is True
```

#### Fixture Cleanup with `yield`

Use `yield` instead of `return` to add teardown code:

```python
@pytest.fixture
def temporary_file():
    """Create a temp file, yield it, then clean up."""
    import tempfile, os
    fd, path = tempfile.mkstemp()
    with os.fdopen(fd, 'w') as f:
        f.write('test data')
    yield path
    os.unlink(path)  # Cleanup after test


def test_read_temp_file(temporary_file):
    with open(temporary_file) as f:
        content = f.read()
    assert content == 'test data'
    # After test, temporary_file is deleted
```

#### Built-in Fixtures

pytest provides built-in fixtures like `tmp_path`, `capsys`, `monkeypatch`:

```python
def test_tmp_path(tmp_path):
    """tmp_path creates a temporary directory unique to each test."""
    d = tmp_path / "subdir"
    d.mkdir()
    f = d / "hello.txt"
    f.write_text("Hello, World!")
    assert f.read_text() == "Hello, World!"

def test_capsys(capsys):
    """capsys captures stdout/stderr."""
    print("Hello from stdout!")
    captured = capsys.readouterr()
    assert captured.out == "Hello from stdout!\n"
```

### Organizing Test Files

```text
project/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   └── services.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # Shared fixtures (available to all tests)
│   ├── test_models.py
│   ├── test_routes.py
│   └── test_services.py
├── requirements.txt
└── run.py
```

Place shared fixtures in `conftest.py` — pytest automatically makes them
available to all test files in the same directory:

```python
# tests/conftest.py
import pytest
from models import User

@pytest.fixture
def sample_user():
    return User(username='admin', email='admin@test.com', password='Admin123')
```

---

## Writing Functional Tests with pytest

Functional tests validate that API endpoints work correctly end-to-end.
With Flask, pytest's fixtures make this straightforward.

### Setting Up a Test Client

Flask provides a `test_client()` that simulates HTTP requests without
running a real server.

#### Application Setup

```python
# app.py
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bugzot.db'
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return jsonify({"message": "Welcome to BugZot!"})

@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([{"id": u.id, "username": u.username, "email": u.email}
                    for u in users])

@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    user = User(username=data['username'], email=data['email'])
    db.session.add(user)
    db.session.commit()
    return jsonify({"id": user.id, "username": user.username}), 201
```

#### Functional Test with Temp Database

```python
# tests/test_routes.py
import os
import sys
import tempfile
import pytest

sys.path.append('.')

import app as bugzot


@pytest.fixture(scope='module')
def test_client():
    """Fixture: set up Flask test client with temporary database."""
    # Create a temporary file for the test database
    db_fd, bugzot.app.config['DATABASE'] = tempfile.mkstemp()
    bugzot.app.config['TESTING'] = True
    bugzot.app.config['SQLALCHEMY_DATABASE_URI'] = \
        f'sqlite:///{bugzot.app.config["DATABASE"]}'

    # Create the test client
    client = bugzot.app.test_client()

    # Set up the database within application context
    with bugzot.app.app_context():
        bugzot.db.create_all()

    # Yield the client — tests run here
    yield client

    # Cleanup: close and remove temp database
    os.close(db_fd)
    os.unlink(bugzot.app.config['DATABASE'])


class TestIndexRoute:
    def test_index_returns_200(self, test_client):
        """GET / should return 200 OK."""
        resp = test_client.get('/')
        assert resp.status_code == 200

    def test_index_returns_json(self, test_client):
        """GET / should return JSON."""
        resp = test_client.get('/')
        assert resp.content_type == 'application/json'

    def test_index_message(self, test_client):
        """GET / should contain welcome message."""
        resp = test_client.get('/')
        data = resp.get_json()
        assert 'message' in data
        assert data['message'] == 'Welcome to BugZot!'


class TestUserRoutes:
    def test_get_users_empty(self, test_client):
        """GET /users should return empty list initially."""
        resp = test_client.get('/users')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data == []

    def test_create_user(self, test_client):
        """POST /users should create a new user."""
        resp = test_client.post('/users', json={
            'username': 'joe',
            'email': 'joe@gmail.com',
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert data['username'] == 'joe'

    def test_get_users_after_creation(self, test_client):
        """GET /users should show created users."""
        # First create a user
        test_client.post('/users', json={
            'username': 'alice',
            'email': 'alice@test.com',
        })
        # Then fetch all users
        resp = test_client.get('/users')
        data = resp.get_json()
        assert len(data) == 1
        assert data[0]['username'] == 'alice'

    def test_create_user_missing_fields(self, test_client):
        """POST /users without required fields should fail."""
        resp = test_client.post('/users', json={
            'username': 'bob',
            # Missing 'email'
        })
        assert resp.status_code == 400  # Bad request
```

### How the Yield Fixture Works

```text
@pytest.fixture(scope='module')
def test_client():
    # ┌── SETUP ──────────────────────────────┐
    db_fd, path = tempfile.mkstemp()          # Create temp DB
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

### Testing Authenticated Endpoints

For endpoints that require authentication, add a login step to your fixture:

```python
@pytest.fixture
def authenticated_client(test_client):
    """Log in and return an authenticated test client."""
    test_client.post('/auth/login', json={
        'username': 'admin',
        'password': 'Admin123',
    })
    # The session cookie is stored in the client
    return test_client


def test_protected_endpoint(authenticated_client):
    """Test an endpoint that requires authentication."""
    resp = authenticated_client.get('/admin/dashboard')
    assert resp.status_code == 200
```

---

## Summary

| Approach | Pros | When to Use |
|---|---|---|
| **unittest** | Built-in, no install, OOP, comprehensive assertions | Simple projects, when you can't install third-party libs |
| **pytest** | Better assertions, scoped fixtures, flexible style, rich plugins | Most Python projects — the industry standard |
| **Functional tests** | Test real API behavior, catch integration issues | Web applications, REST APIs |

- **unittest** uses `TestCase` classes, `setUp`/`tearDown`, and `self.assertEqual`-style assertions
- **pytest** uses plain `assert`, fixtures with scope (`function`/`class`/`module`/`session`), and automatic test discovery
- **Fixtures with `yield`** enable clean setup/teardown in a single function
- **Flask test client** (`app.test_client()`) simulates HTTP without a real server
- **Temp database** (`tempfile.mkstemp()`) gives each test run an isolated SQLite DB
- Runnable examples are in the `code/` directory
