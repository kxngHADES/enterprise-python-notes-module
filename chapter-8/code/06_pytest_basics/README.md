# pytest Basics — Writing Unit Tests with pytest

## Files

| File | Purpose |
|---|---|
| `models.py` | Application models (BEFORE: no tests) |
| `test_models.py` | pytest unit tests with fixtures (AFTER) |
| `conftest.py` | Shared fixtures auto-available to all tests |
| `test_fixtures.py` | Demonstrates fixture scopes and built-in fixtures |

## How to run

```bash
pip install pytest

# Run all tests
pytest . -v

# Run a specific file
pytest test_models.py -v

# Run tests matching a keyword
pytest -k "user" -v

# Run with verbose output
pytest -v --tb=short
```

## Key features demonstrated

| Feature | Example |
|---|---|
| **Function-scoped fixtures** | `@pytest.fixture` — fresh per test |
| **Module-scoped fixtures** | `@pytest.fixture(scope='module')` — shared across module |
| **Class-scoped fixtures** | `@pytest.fixture(scope='class')` — shared across class |
| **Session-scoped fixtures** | `@pytest.fixture(scope='session')` — one per run |
| **conftest.py** | Shared fixtures → auto-available to all test files |
| **Parametrized tests** | `@pytest.mark.parametrize` — same test, multiple inputs |
| **Built-in tmp_path** | Isolated temp directory per test |
| **Built-in capsys** | Capture stdout/stderr |
| **Built-in monkeypatch** | Temporarily modify objects |
| **Plain assert** | `assert x == y` (no `self.assertEqual`) |

## pytest vs unittest comparison

| Aspect | unittest | pytest |
|---|---|---|
| Assertions | `self.assertEqual(a, b)` | `assert a == b` |
| Test discovery | `unittest.main()` or `discover` | Automatic (`test_*.py`) |
| Fixture scopes | `setUp`/`tearDown` only | function/class/module/session |
| Fixture cleanup | `tearDown` method | `yield` in fixture function |
| Parametrized | Not built-in | `@pytest.mark.parametrize` |
| Shared fixtures | Base class or import | `conftest.py` (auto-discovered) |
| Test style | Must subclass `TestCase` | Functions or classes |

## Key takeaway

pytest is the industry standard for Python testing. Plain `assert` statements,
scoped fixtures with `yield` cleanup, parametrized tests, and `conftest.py`
make it more flexible and less boilerplate than unittest.
