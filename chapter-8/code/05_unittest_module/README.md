# unittest Module — Writing Unit Tests with Python's Built-in Library

## Files

| File | Purpose |
|---|---|
| `helpers.py` | Helper functions (BEFORE: no tests) |
| `test_helpers_unittest.py` | Unit tests using `unittest.TestCase` (AFTER) |
| `test_suite.py` | Demonstrates `TestSuite` aggregation |

## How to run

```bash
# Run all tests
python test_helpers_unittest.py -v

# Or using the module runner
python -m unittest test_helpers_unittest -v

# Run a specific test class
python -m unittest test_helpers_unittest.TestStripPassword -v

# Run a specific test method
python -m unittest test_helpers_unittest.TestStripPassword.test_strip_whitespace -v

# Run the test suite
python test_suite.py -v

# Discover and run all tests in the directory
python -m unittest discover -v
```

## Key features demonstrated

| Feature | Example |
|---|---|
| `TestCase` subclass | `class TestStripPassword(unittest.TestCase)` |
| `assertEqual` | `self.assertEqual(a, b)` |
| `assertTrue` / `assertFalse` | `self.assertTrue(validate_password_strength('Abcdefg1'))` |
| `assertIsInstance` | `self.assertIsInstance(result, str)` |
| `assertIsNotNone` | `self.assertIsNotNone(user)` |
| `setUp` / `tearDown` | Per-test fixture setup/cleanup |
| `TestSuite` | Aggregate tests from multiple classes |
| `unittest.main()` | Entry point for running tests |

## Key takeaway

unittest is built into Python — no install needed. It's object-oriented,
supports fixtures, test suites, and has a built-in runner. However,
assertions are method-based (`self.assertEqual`) rather than using
plain Python `assert`, and fixtures have only `setUp`/`tearDown` (no
scoping beyond per-test or per-class).
