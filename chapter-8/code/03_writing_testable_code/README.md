# Writing Testable Code — Before vs After

## Files

| File | Before/After | Topic |
|---|---|---|
| `encrypt_password_before.py` | BEFORE | Multi-responsibility + non-deterministic `encrypt_password` |
| `encrypt_password_after.py` | AFTER | Single-responsibility + deterministic version |
| `test_encrypt_password.py` | Tests | Both versions compared |
| `global_state_before.py` | BEFORE | Code depending on global `DATABASE_URL`, `API_KEY` |
| `global_state_after.py` | AFTER | Dependency injection with `Config` dataclass |
| `test_global_state.py` | Tests | Both versions compared |
| `constructor_before.py` | BEFORE | Constructor that connects to SMTP server |
| `constructor_after.py` | AFTER | Constructor that only stores dependencies |
| `test_constructor.py` | Tests | Both versions compared |

## How to run

```bash
pip install pytest

# Run all tests
pytest . -v
```

## What to observe

**encrypt_password_before.py:**
- Generates salt internally → non-deterministic → can't test with expected values
- Does two things (salt generation + hashing) → two reasons to change

**encrypt_password_after.py:**
- Salt is a parameter → deterministic → easy to test with known inputs
- Separate `generate_salt()` function → each has single responsibility

**global_state_before.py:**
- Global `DATABASE_URL` means you can't test with a different DB URL
- Changing global state in one test leaks to other tests

**global_state_after.py:**
- Config is passed explicitly → each test creates its own config
- Two repositories can coexist with different configs

**constructor_before.py:**
- `EmailService()` connects to SMTP → instantiation is slow, needs network
- Can't even create the object in tests without an SMTP server

**constructor_after.py:**
- Constructor only stores `server` → instantiation is instant
- Tests pass a `MagicMock()` → no network needed
- Production setup is done in a separate factory function

## Key takeaway

Small design decisions (remove global state, inject dependencies, keep
constructors light) make the difference between code that is easy to test
and code that is nearly impossible to test.
