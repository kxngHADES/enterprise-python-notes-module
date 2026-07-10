# Integration Testing — Before (No Tests) vs After (With pytest)

## Files

| File | Purpose |
|---|---|
| `database.py` | In-memory SQLite database layer (before: no tests) |
| `order_service.py` | Order creation logic (before: no tests) |
| `seed_data.py` | Test data seeder |
| `test_order_integration.py` | Integration tests using real DB (after) |

## How to run

```bash
pip install pytest

# Run integration tests
pytest test_order_integration.py -v
```

## What to observe

**database.py + order_service.py:** These work with a real SQLite database.
Without integration tests, schema changes (e.g. renaming a column) or
type mismatches (e.g. Decimal vs REAL) would only be caught in production.

**test_order_integration.py:** Each test gets a fresh in-memory database with
seeded data. Tests verify:
- Order creation with valid/invalid users
- Empty product lists
- Nonexistent products
- Multiple orders for the same user
- Database isolation between tests
- Floating-point precision

## Unit vs Integration in this example

| Aspect | Unit Test (01_unit_testing) | Integration Test (this dir) |
|---|---|---|
| Database | Mocked | Real SQLite in-memory |
| Dependencies | `unittest.mock.patch` | Real schema + seed data |
| Catches | Logic bugs | Schema changes, FK violations, data flow |
| Speed | Milliseconds | ~100ms per test |

## Key takeaway

Integration tests use real components (real database, real API) to verify that
the pieces work together. They catch issues that unit tests miss because they
bypass mocked interfaces.
