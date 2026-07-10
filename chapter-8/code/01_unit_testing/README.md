# Unit Testing — Before (No Tests) vs After (With pytest)

## Files

| File | Purpose |
|---|---|
| `calculator.py` | Functions with NO tests (before) |
| `test_calculator.py` | Unit tests for calculator.py (after) |
| `user_service.py` | Functions depending on external SMTP (before) |
| `test_user_service.py` | Unit tests with mocked SMTP (after) |
| `users.json` | Test data file |

## How to run

```bash
pip install pytest

# Run all unit tests
pytest test_calculator.py -v
pytest test_user_service.py -v

# Run all tests in the directory
pytest . -v
```

## What to observe

**calculator.py:** Functions with no tests. Bugs like case-sensitive tier
matching, negative prices, and invalid email formats could go undetected.

**test_calculator.py:** Tests expose edge cases:
- What happens with "Gold" vs "gold"?
- What happens with empty email strings?
- What happens with None input?

**user_service.py:** Depends on a real SMTP server — can't run without network.

**test_user_service.py:** Uses `unittest.mock.patch` to mock SMTP. Tests run
instantly without any real server. Tests verify *logic* (is email sent? is
failure handled?) without the external dependency.

## Key takeaway

Unit tests catch bugs early, document expected behavior, and make refactoring
safe. Mock external dependencies to keep tests fast and reliable.
