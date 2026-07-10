# The Importance of Testing

![Testing Hierarchy](figures/testing_heirarchy.png)

## Overview — Why Test?

As developers, we focus on solving challenging problems and building complex
systems. But how often do we consider all the ways our code can **fail**?

Testing answers four critical questions:

1. Are the individual components performing as expected?
2. Does the data flow correctly from one component to another?
3. Is the final outcome what we intended?
4. Does the application handle unexpected inputs without crashing?

### Benefits of Thorough Testing

| Benefit | Description |
|---|---|
| **Early bug detection** | Bugs found in development cost 10-100x less to fix than bugs found in production |
| **Increased reliability** | Users trust an app that consistently produces correct results |
| **Robustness** | Graceful handling of invalid inputs instead of crashes or data loss |
| **Reduced maintenance costs** | Fewer production incidents = fewer engineer hours firefighting |

```python
# The cost of fixing bugs at different stages
bug_costs = {
    "during_development": 1,      # $1
    "during_testing": 5,          # $5
    "in_production": 100,         # $100
}

# If you find and fix 100 bugs in development vs production:
saved = (bug_costs["in_production"] - bug_costs["during_development"]) * 100
print(f"Saving by testing early: ${saved}")
# Output: Saving by testing early: $9,900
```

---

## The Different Kinds of Testing

Testing is not a single activity — it occurs at multiple levels throughout
the development lifecycle:

```text
                  ┌─────────────────────┐
                  │  Acceptance Testing  │  ← Does the app meet business requirements?
                  └─────────────────────┘
                           ↑
                  ┌─────────────────────┐
                  │    System Testing    │  ← Does the complete system work?
                  └─────────────────────┘
                           ↑
                  ┌─────────────────────┐
                  │ Integration Testing  │  ← Do components work together?
                  └─────────────────────┘
                           ↑
                  ┌─────────────────────┐
                  │    Unit Testing      │  ← Does each component work in isolation?
                  └─────────────────────┘
```

This chapter focuses on **Unit Testing** and **Integration Testing** — the two
levels most relevant to developers.

---

## Unit Testing

### What Is a Unit Test?

A **unit test** tests a single component (function, method, or class) **in
isolation** from the rest of the application. Any dependencies (database,
network, filesystem) are replaced with **mocks** or **stubs**.

### Characteristics of Unit Tests

| Feature | Description |
|---|---|
| **Scope** | Single function/method/class |
| **Isolation** | No real DB, network, or filesystem calls |
| **Speed** | Milliseconds — run hundreds in seconds |
| **Automation** | Fully automated; run with one command |
| **When written** | During development (or before, for TDD) |

### Before — No Unit Tests

```python
# calculator.py — no tests, bugs likely undiscovered
def calculate_discount(price: float, user_tier: str) -> float:
    """Calculate discount based on user tier."""
    discounts = {"gold": 0.2, "silver": 0.1, "bronze": 0.05}
    if user_tier in discounts:
        return price * (1 - discounts[user_tier])
    return price

def validate_email(email: str) -> bool:
    """Check if email looks valid."""
    return "@" in email and "." in email.split("@")[-1]

# Problem: untested code
# - What if user_tier is "platinum"?
# - What if price is negative?
# - What if email has multiple "@" symbols?
```

### After — With Unit Tests (pytest)

```python
# test_calculator.py
import pytest
from calculator import calculate_discount, validate_email

class TestCalculateDiscount:
    def test_gold_tier(self):
        assert calculate_discount(100, "gold") == 80.0

    def test_silver_tier(self):
        assert calculate_discount(100, "silver") == 90.0

    def test_bronze_tier(self):
        assert calculate_discount(100, "bronze") == 95.0

    def test_unknown_tier_no_discount(self):
        assert calculate_discount(100, "platinum") == 100.0

    def test_zero_price(self):
        assert calculate_discount(0, "gold") == 0.0

    def test_negative_price(self):
        assert calculate_discount(-50, "gold") == -40.0  # Should this be allowed?

class TestValidateEmail:
    def test_valid_email(self):
        assert validate_email("user@example.com") == True

    def test_missing_at_symbol(self):
        assert validate_email("userexample.com") == False

    def test_missing_domain(self):
        assert validate_email("user@.com") == True  # Bug? Should this be invalid?

    def test_multiple_at_symbols(self):
        assert validate_email("user@domain@example.com") == True  # Bug!
```

```bash
# Run all tests with pytest
# pytest test_calculator.py -v

# Output:
# test_calculator.py::TestCalculateDiscount::test_gold_tier PASSED
# test_calculator.py::TestCalculateDiscount::test_silver_tier PASSED
# test_calculator.py::TestCalculateDiscount::test_bronze_tier PASSED
# test_calculator.py::TestCalculateDiscount::test_unknown_tier_no_discount PASSED
# test_calculator.py::TestCalculateDiscount::test_zero_price PASSED
# test_calculator.py::TestCalculateDiscount::test_negative_price PASSED
# test_calculator.py::TestValidateEmail::test_valid_email PASSED
# test_calculator.py::TestValidateEmail::test_missing_at_symbol PASSED
# test_calculator.py::TestValidateEmail::test_missing_domain PASSED
# test_calculator.py::TestValidateEmail::test_multiple_at_symbols PASSED  ← Unnoticed bug!
```

**Key insight:** Writing tests exposes ambiguous behavior. The `validate_email`
tests revealed two edge cases that might be bugs — this is the value of testing.

### Using Mocks to Isolate Components

When a function depends on an external service, we **mock** it so the unit test
doesn't actually call the real service:

```python
# user_service.py — depends on an external email service
import smtplib

def send_welcome_email(user_email: str) -> bool:
    """Send a welcome email. Returns True if successful."""
    try:
        with smtplib.SMTP("smtp.example.com", 587) as server:
            server.starttls()
            server.login("bot@example.com", "password")
            server.sendmail("bot@example.com", [user_email],
                          f"Subject: Welcome!\n\nHello {user_email}")
        return True
    except Exception:
        return False
```

```python
# test_user_service.py — mocking the SMTP server
from unittest.mock import patch
from user_service import send_welcome_email

def test_send_welcome_email_success():
    """Test the logic WITHOUT actually connecting to SMTP."""
    with patch("smtplib.SMTP") as mock_smtp:
        # Configure the mock to return a successful response
        mock_instance = mock_smtp.return_value.__enter__.return_value

        result = send_welcome_email("user@example.com")

        assert result == True
        mock_instance.sendmail.assert_called_once()  # Verify it was called

def test_send_welcome_email_failure():
    """Test failure handling without actually crashing."""
    with patch("smtplib.SMTP") as mock_smtp:
        mock_instance = mock_smtp.return_value.__enter__.return_value
        mock_instance.sendmail.side_effect = Exception("Connection refused")

        result = send_welcome_email("user@example.com")

        assert result == False  # Gracefully handled
```

```bash
# Run with: pytest test_user_service.py -v
# Both tests pass — no real SMTP server needed!
```

### Unit Testing Best Practices

| Practice | Why |
|---|---|
| **Test one thing per test** | Clear failure messages, easier to debug |
| **Use descriptive test names** | `test_gold_tier_discount_applied` not `test_1` |
| **Mock external dependencies** | Keep tests fast and isolated |
| **Test edge cases** | Empty input, negative values, boundary conditions |
| **Run tests frequently** | Run after every change — catch regressions immediately |
| **Aim for high coverage** | But 100% coverage doesn't mean zero bugs |

---

## Integration Testing

### What Is an Integration Test?

An **integration test** verifies that multiple components work together
correctly. Unlike unit tests (which mock dependencies), integration tests use
**real** components — real databases, real API calls, real filesystems.

### Characteristics of Integration Tests

| Feature | Description |
|---|---|
| **Scope** | Multiple components + their interfaces |
| **Isolation** | Real dependencies (DB, API, filesystem) |
| **Speed** | Slower — seconds to minutes |
| **Automation** | Can be automated, but may need test infrastructure |
| **When written** | After unit testing phase |

### Before — No Integration Tests

```python
# order_service.py — no integration tests
from database import db

def create_order(user_id: int, product_ids: list[int]) -> dict:
    """Create an order in the database."""
    # What if the DB schema changes?
    # What if product_ids is empty?
    # What if the user doesn't exist?
    order = db.orders.insert({
        "user_id": user_id,
        "products": product_ids,
        "status": "pending",
        "total": calculate_total(product_ids)
    })
    return order
```

Without integration tests, you won't discover until production that:
- The database column `products` was renamed to `product_ids`
- The `calculate_total` function returns `Decimal` but the DB expects `float`
- The user with `user_id=999` doesn't exist (foreign key violation)

### After — With Integration Tests

```python
# test_order_integration.py
import pytest
from database import db
from order_service import create_order

class TestOrderIntegration:
    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        """Set up a test database before each test, clean up after."""
        db.connect(":memory:")     # In-memory SQLite for testing
        db.create_tables()          # Create schema
        yield
        db.drop_tables()            # Clean up
        db.disconnect()

    def test_create_order_with_valid_data(self):
        """Integration test: create an order with real DB."""
        user_id = db.users.insert({"name": "Test User", "email": "test@test.com"})
        order = create_order(user_id, [1, 2, 3])

        assert order["status"] == "pending"
        assert len(order["products"]) == 3

        # Verify it was actually persisted
        saved = db.orders.find_one(order["id"])
        assert saved is not None
        assert saved["user_id"] == user_id

    def test_create_order_with_nonexistent_user(self):
        """Integration test: what happens when user doesn't exist?"""
        with pytest.raises(Exception):  # Expect a foreign key error
            create_order(user_id=99999, product_ids=[1])
```

```bash
# Run integration tests (slower but more realistic)
# pytest test_order_integration.py -v
```

### Unit Test vs Integration Test — Comparison

| Aspect | Unit Test | Integration Test |
|---|---|---|
| **Scope** | Single function/class | Multiple components |
| **Dependencies** | Mocked | Real |
| **Speed** | Milliseconds | Seconds to minutes |
| **Failure meaning** | Component logic is wrong | Components don't work together |
| **Setup** | Minimal | Test database, test server needed |
| **Cost to maintain** | Low | Higher |

### The Testing Pyramid

```text
            /\           Acceptance: E2E scenarios (few)
           /  \
          /    \
         / Syst \
        /  em    \
       /──────────\
      / Integration \      Integration: Component interactions
     /     tests      \    (some)
    /──────────────────\
   /   Unit tests       \   Unit: Individual components (many)
  /──────────────────────\
```

**Rule of thumb:**
- Many unit tests (fast, isolated, cover logic)
- Some integration tests (verify components work together)
- Few system/acceptance tests (end-to-end, slow, expensive)

---

## Real-World Case: Knight Capital's $440M Bug

In 2012, **Knight Capital Group** deployed untested code to production. A
deleted line of code caused their trading system to start buying and selling
stocks at an alarming rate. In 45 minutes, they lost **$440 million** and
the company was forced to sell itself.

```
Timeline:
  09:30 AM  — Deployed code with a deleted line (no unit test caught it)
  09:30 AM  — System started erroneous trades
  10:15 AM  — $440 million lost in 45 minutes
  Next day — Company acquired for pennies on the dollar
```

**What went wrong:**
- A developer deleted one line of code during refactoring
- No unit test covered that specific code path
- No integration test verified the trading flow
- The code was deployed without review

**Lesson:** A single untested line of code can destroy a company. Testing isn't
just a "nice to have" — it's a business necessity.

---

## Summary

- **Testing** answers: do components work? Does the flow work? Are edge cases handled?
- **Benefits:** early bug detection, reliability, robustness, lower maintenance costs
- **Unit testing:** tests individual components in isolation with mocked dependencies
  - Fast, automated, runs during development
  - Catches logic bugs before they propagate
- **Integration testing:** tests component interactions with real dependencies
  - Slower but catches interface mismatches and data flow issues
  - Uses test databases, test servers
- **Testing Pyramid:** many unit tests → some integration tests → few system/acceptance tests
- **Real-world proof:** Knight Capital's $440M loss from one untested line of code
- Runnable code examples are in the `code/` directory
