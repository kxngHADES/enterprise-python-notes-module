# TDD Workflow — Red → Green → Refactor

## Files

| File | Purpose |
|---|---|
| `test_shopping_cart.py` | Tests written FIRST (TDD approach) |
| `shopping_cart.py` | Implementation written to pass tests |

## TDD Process

This example demonstrates building a `ShoppingCart` class via TDD:

1. **RED** — Write `test_empty_cart_total()` → fails (no `ShoppingCart` class)
2. **GREEN** — Implement minimum `ShoppingCart` → test passes
3. **REFACTOR** — Clean up code (e.g., introduce `Item` dataclass)
4. **Repeat** — Add `test_add_item_increases_total()` → RED
5. **GREEN** — Implement `add_item()` → test passes
6. ... continue through 14 tests

## How to run

```bash
pip install pytest

# Run all tests
pytest test_shopping_cart.py -v
```

## What to observe

The test file is structured to show the TDD progression:
- Each test adds a new requirement
- The implementation is the MINIMUM needed to pass all tests
- After all tests pass, refactoring (e.g., adding `Item` dataclass) is safe
- Tests cover edge cases: zero price, negative price, duplicate names, non-existent removal

## Trying TDD yourself

1. Delete `shopping_cart.py`
2. Uncomment the first test
3. Run tests → RED
4. Write the minimum code to make it pass
5. Uncomment the next test → RED → GREEN → repeat

## Key takeaway

TDD forces you to think about the *interface* before the *implementation*.
This produces modular, testable code with high coverage from day one.
