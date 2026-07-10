# Building an Application with Testing in Mind

Knowing *that* testing is important isn't enough — we must also design our
code so that it *can* be tested easily. This chapter covers the key guidelines
for writing testable code, followed by an introduction to Test-Driven Development.

---

## Writing Testable Code — Guidelines

### 1. Single Responsibility

Every component (function, method, class) should have **one clear responsibility**.
When a component does multiple things, tests become brittle — a change to any
responsibility can break the tests for all of them.

#### BEFORE — Multiple Responsibilities

```python
import secrets
import hashlib

def encrypt_password(password: str) -> tuple:
    """
    TWO responsibilities in one function:
    1. Generate a random salt
    2. Hash the password with that salt
    """
    salt = secrets.token_bytes(8)
    passwd_hash = hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 10000
    ).hex()
    return (passwd_hash, salt)
```

**Problems for testing:**
- Can't test hashing logic independently of salt generation
- If salt generation changes, all hash tests are affected
- The function has two reasons to change

#### AFTER — Single Responsibility

```python
import hashlib

def encrypt_password(password: str, salt: bytes) -> str:
    """
    ONE responsibility: hash the password with the given salt.
    Salt generation is now a separate concern.
    """
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 10000
    ).hex()
```

```python
# salt_generator.py — separate module for salt generation
import secrets

def generate_salt(length: int = 8) -> bytes:
    """Single responsibility: generate cryptographic salt."""
    return secrets.token_bytes(length)
```

**Testing benefit**: we can now test `encrypt_password` with known inputs and
get deterministic, verifiable outputs:

```python
def test_encrypt_password_deterministic():
    salt = b'\x00\x01\x02\x03\x04\x05\x06\x07'
    result = encrypt_password("hello", salt)
        expected = "5cd7d65ca5f3f3b5d2f459b917184b251155c97000c1d7c5f0a72de09a469a62"
    assert result == expected
```

---

### 2. Avoid Non-Determinism

**Non-deterministic code** produces different outputs for the same inputs.
This makes tests unreliable — they might pass sometimes and fail other times.

#### Sources of Non-Determinism

| Source | Example | How to Fix |
|---|---|---|
| Randomness | `random.randint()`, `secrets.token_bytes()` | Inject random values as parameters |
| Time/Date | `datetime.now()` | Accept a `datetime` parameter with a default |
| Network | `requests.get()` | Mock or inject a client |
| Filesystem | `open()` | Use temporary files or inject a file handle |

#### BEFORE — Non-Deterministic

```python
import random

def roll_dice(sides: int = 6) -> int:
    """Returns a random number — impossible to test deterministically."""
    return random.randint(1, sides)
```

#### AFTER — Deterministic

```python
import random

def roll_dice(sides: int = 6, rng: random.Random | None = None) -> int:
    """Accept a random generator as parameter for testability."""
    if rng is None:
        rng = random  # Use the global random module in production
    return rng.randint(1, sides)
```

```python
# Test
def test_roll_dice_deterministic():
    """Use a seeded Random for predictable results."""
    rng = random.Random(42)
    assert roll_dice(6, rng) == 6  # Seeded, always the same!
```

---

### 3. Avoid Global State

Global state (global variables, singletons, module-level config) creates
**hidden dependencies** between components. During testing:

- You must carefully set up and tear down global state for each test
- Tests can interfere with each other if they share global state
- Parallel test execution becomes nearly impossible

#### BEFORE — Global State

```python
# config.py — global module-level config
DATABASE_URL = "localhost:5432"
API_KEY = "prod-key-12345"
DEBUG_MODE = False

# user_repo.py — depends on global config
import config

class UserRepository:
    def fetch_all(self) -> list:
        # Uses global DATABASE_URL — can't change for tests
        print(f"Connecting to {config.DATABASE_URL}")
        # ... database query ...
        return []
```

**Problems:**
- Can't test with a different database URL without modifying `config` module
- Changing `config` for one test affects other tests
- Global state persists between tests

#### AFTER — Dependency Injection

```python
# user_repo.py — config injected via constructor
from dataclasses import dataclass

@dataclass
class Config:
    database_url: str
    api_key: str
    debug_mode: bool = False

class UserRepository:
    def __init__(self, config: Config):
        self.config = config

    def fetch_all(self) -> list:
        print(f"Connecting to {self.config.database_url}")
        # ... database query ...
        return []
```

```python
# Test
def test_user_repository_with_test_config():
    # Use a test-specific config — no global state needed
    test_config = Config(
        database_url="localhost:5433",  # Test database
        api_key="test-key",
        debug_mode=True,
    )
    repo = UserRepository(test_config)
    result = repo.fetch_all()
    assert result == []
```

---

### 4. Avoid Too Much Logic in Constructors

Constructors should **set up object state** — they should not do real work
like network calls, file I/O, or heavy computation. When constructors do
real work, every test that instantiates the class must deal with those side
effects.

#### BEFORE — Constructor Does Real Work

```python
import smtplib

class EmailService:
    def __init__(self):
        """Constructor does real work: connects to SMTP server."""
        self.server = smtplib.SMTP("smtp.example.com", 587)
        self.server.starttls()
        self.server.login("bot@example.com", "password")
        self.connected = True

    def send(self, to: str, subject: str, body: str):
        if not self.connected:
            raise RuntimeError("Not connected")
        self.server.sendmail("bot@example.com", [to],
                            f"Subject: {subject}\n\n{body}")
```

**Problems:**
- Every test that creates `EmailService` connects to a real SMTP server
- Tests fail without network access
- Tests are slow (network latency for every instantiation)

#### AFTER — Constructor Only Sets Up State

```python
import smtplib
from typing import Protocol

class SmtpClient(Protocol):
    """Protocol for SMTP client — allows mocking."""
    def sendmail(self, from_addr: str, to_addrs: list[str],
                 msg: str) -> dict: ...

class EmailService:
    def __init__(self, server: SmtpClient):
        """Constructor only stores dependencies — no real work."""
        self.server = server

    def send(self, to: str, subject: str, body: str):
        self.server.sendmail("bot@example.com", [to],
                            f"Subject: {subject}\n\n{body}")
```

```python
# Test — uses a mock, no real SMTP connection
from unittest.mock import MagicMock

def test_email_service_with_mock():
    mock_server = MagicMock()
    service = EmailService(mock_server)  # Instant — no network!

    service.send("test@test.com", "Hello", "Body")

    mock_server.sendmail.assert_called_once()
```

---

## Test-Driven Development (TDD)

TDD is a development process where **tests are written before the code**.
The cycle is:

```text
  ┌─────────────┐
  │  RED        │  Write a failing test
  │  (test      │
  │   fails)    │
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐
  │  GREEN      │  Write the simplest code to make it pass
  │  (test      │
  │   passes)   │
  └──────┬──────┘
         │
         ▼
  ┌─────────────┐
  │  REFACTOR   │  Clean up the code while tests keep passing
  │  (tests     │
  │   still     │
  │   pass)     │
  └──────┬──────┘
         │
         └──────→ Repeat
```

### Step-by-Step Example

Let's build a shopping cart using TDD.

#### Step 1: RED — Write a Failing Test

```python
# test_shopping_cart.py — written BEFORE any implementation
import pytest

class TestShoppingCart:
    def test_empty_cart_total(self):
        """A new cart should have a total of 0."""
        cart = ShoppingCart()
        assert cart.total() == 0.0
```

Run the test — it fails because `ShoppingCart` doesn't exist yet:
```bash
# pytest test_shopping_cart.py
# ERROR — ImportError: cannot import name 'ShoppingCart'
```

#### Step 2: GREEN — Write the Minimum Code to Pass

```python
# shopping_cart.py — minimal implementation
class ShoppingCart:
    def total(self) -> float:
        return 0.0
```

Run the test — it passes:
```bash
# pytest test_shopping_cart.py -v
# test_shopping_cart.py::TestShoppingCart::test_empty_cart_total PASSED
```

#### Step 3: RED — Add Another Test

```python
# Add to test_shopping_cart.py
    def test_add_item_increases_total(self):
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        assert cart.total() == 1.50
```

Test fails — `add_item` doesn't exist yet.

#### Step 4: GREEN — Implement

```python
class ShoppingCart:
    def __init__(self):
        self.items: list[tuple[str, float]] = []

    def add_item(self, name: str, price: float):
        self.items.append((name, price))

    def total(self) -> float:
        return sum(price for _, price in self.items)
```

#### Step 5: REFACTOR — Clean Up

Tests still pass. Now we can refactor with confidence:
```python
from dataclasses import dataclass

@dataclass
class Item:
    name: str
    price: float

class ShoppingCart:
    def __init__(self):
        self.items: list[Item] = []

    def add_item(self, name: str, price: float):
        self.items.append(Item(name, price))

    def total(self) -> float:
        return sum(item.price for item in self.items)

    def __len__(self) -> int:
        return len(self.items)
```

#### Step 6: Repeat — More Tests

```python
# test_shopping_cart.py
    def test_cart_with_multiple_items(self):
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        cart.add_item("Banana", 0.75)
        cart.add_item("Cherry", 2.00)
        assert cart.total() == 4.25
        assert len(cart) == 3

    def test_remove_item(self):
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        cart.add_item("Banana", 0.75)
        cart.remove_item("Apple")
        assert cart.total() == 0.75
        assert len(cart) == 1

    def test_clear_cart(self):
        cart = ShoppingCart()
        cart.add_item("Apple", 1.50)
        cart.add_item("Banana", 0.75)
        cart.clear()
        assert cart.total() == 0.0
        assert len(cart) == 0
```

Each test is written BEFORE the corresponding implementation — driving the
design of the code.

### Benefits of TDD

| Benefit | Description |
|---|---|
| **Fewer defects** | Tests catch bugs at the moment code is written, not weeks later |
| **Living documentation** | Tests show exactly how each component is expected to behave |
| **Modular design** | Writing tests first forces you to design testable, decoupled interfaces |
| **Safe refactoring** | The test suite catches regressions when you change code |
| **Development speed** | Reduces debugging time — you know exactly when and where a bug was introduced |

### Common TDD Pitfalls

| Pitfall | Solution |
|---|---|
| Writing too-large tests | Each test should verify ONE behavior |
| Testing implementation details | Test public behavior, not private methods |
| Skipping the refactor step | Always clean up — tests alone don't ensure good design |
| Writing tests that are too slow | Keep unit tests fast; use mocks for slow dependencies |

---

## Summary

- **Single responsibility** — each component should do one thing, making tests focused and resilient to unrelated changes
- **Avoid non-determinism** — inject randomness, time, and external dependencies as parameters so behavior is predictable
- **Avoid global state** — use dependency injection so components can be tested in isolation
- **Avoid logic in constructors** — constructors should only store dependencies; real work happens in methods
- **TDD (Red → Green → Refactor)** — write a failing test first, then the minimum code to pass, then clean up
  - Produces fewer defects, better design, and living documentation
- Runnable code examples are in the `code/` directory
