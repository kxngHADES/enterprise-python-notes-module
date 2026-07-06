# The Singleton Pattern

The Singleton pattern (from *Design Patterns: Elements of Reusable Object-Oriented Software*, a.k.a. Gang of Four) ensures that a class has **exactly one instance** throughout the lifetime of an application. Any component that requests an instance of that class receives the **same object**.

## Why Use Singleton?

Singleton is useful when you need to control access to a shared resource using a single object:

- **Database connections** — every module talks to the same connection pool
- **Log files** — all components write to the same log file
- **Crash-handling / error-reporting mechanisms**
- **Configuration managers** — load settings once, share everywhere
- **Thread pools** — one pool shared across the app

Without Singleton, every module that needs a database connection would create its own — wasting resources and potentially exhausting the connection pool.

## Approach in Other Languages

In most OOP languages (C++, Java, C#), Singleton is implemented by:

1. Making the constructor **private** so no external code can call `new`
2. Providing a **static method** (e.g., `getInstance()`) that creates the instance once and returns it on every subsequent call

```java
public class Database {
    private static Database instance = null;
    private Database() { }  // private constructor

    public static Database getInstance() {
        if (instance == null)
            instance = new Database();
        return instance;
    }
}
```

## The Problem in Python

Python has **no private constructors**. There is no access modifier that prevents external code from calling `__init__`. So we need a different strategy.

**The answer: metaclasses.**

---

## Singleton via Metaclasses

A metaclass is a class whose instances are classes. When you define a class that uses a certain metaclass, the metaclass controls how that class is created and how its instances are created.

The key insight is the **`__call__`** magic method on the metaclass:

| Method | When it runs |
|--------|-------------|
| `__init__` | When the **class** is defined (interpreter parses the `class` block) |
| `__call__` | When an **instance** of the class is created (you call `MyClass()`) |

By overriding `__call__` in the metaclass, we intercept every attempt to create an instance and can return a cached instance instead.

### Singleton Metaclass

```python
class SingletonMeta(type):
    _instance_registry = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instance_registry:
            instance = super().__call__(*args, **kwargs)
            cls._instance_registry[cls] = instance
        return cls._instance_registry[cls]
```

**How it works:**

1. `_instance_registry` is a dictionary that maps each class to its single instance.
2. When `ClassName()` is called, Python invokes the metaclass's `__call__`.
3. `__call__` checks if the class already has an instance in the registry.
4. If **no** instance exists: creates one via `super().__call__(*args, **kwargs)`, stores it in the registry, and returns it.
5. If an instance **already exists**: returns it directly — skipping `__init__`.

### Understanding `__call__` vs `__init__`

```python
class ExampleMeta(type):
    def __init__(cls, name, bases, dct):
        print("__init__ called")
        return super().__init__(name, bases, dct)

    def __call__(cls, *args, **kwargs):
        print("__call__ called")
        return super().__call__(*args, **kwargs)

class Example(metaclass=ExampleMeta):
    def __init__(self):
        print("Example __init__")
```

Output when you run the file:

```
__init__ called
```

Then when you create an instance:

```python
obj = Example()
```

Output:

```
__call__ called
Example __init__
```

**Key takeaway:** `__init__` runs once at class definition time. `__call__` runs every time you try to create an instance. This makes `__call__` the perfect place to enforce Singleton.

---

## Practical Example: Database Connection

Here's a realistic Singleton implementation for a database connection manager:

```python
class Database(metaclass=SingletonMeta):
    def __init__(self, hostname, port, username, password, dbname, **kwargs):
        self.hostname = hostname
        self.port = port
        self.username = username
        self.password = password
        self.dbname = dbname
        self.db_opts = kwargs
        self.connected = False

    def connect(self):
        """Establish a connection with the database."""
        self.connected = True
        print(f"Connected to {self.dbname} on {self.hostname}:{self.port}")

    def disconnect(self):
        """Close the database connection."""
        self.connected = False
        print(f"Disconnected from {self.dbname}")

    def query(self, sql):
        """Execute a query."""
        if not self.connected:
            raise RuntimeError("Database is not connected")
        return f"Executed: {sql}"
```

Now test that only one instance is ever created:

```python
db1 = Database("example.com", 5432, "joe", "changeme", "testdb")
db2 = Database("example.com", 5432, "joe", "changeme", "testdb")

print(db1 is db2)   # True — same object
print(id(db1) == id(db2))  # True — same memory address
```

Both `db1` and `db2` point to the exact same object. The second call to `Database(...)` ignores the arguments and returns the cached instance.

---

## Important Caveats

### 1. Arguments are ignored after the first call

Once the singleton instance exists, subsequent calls still pass through `__call__`, but since the instance is already cached, `__init__` is **never called again**. This means:

```python
db1 = Database("host1", 5432, "user1", "pass1", "db1")
db2 = Database("host2", 9999, "user2", "pass2", "db2")
# db2 is the SAME object as db1 — configured with host1's settings!
```

This can be surprising. A common improvement is to warn or raise if different arguments are provided on subsequent calls.

### 2. Not thread-safe by default

If two threads try to create the instance simultaneously, you could end up with two instances. For thread-safe Singleton, add a lock:

```python
import threading

class ThreadSafeSingletonMeta(type):
    _instance_registry = {}
    _lock = threading.Lock()

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instance_registry:
            with cls._lock:
                if cls not in cls._instance_registry:
                    instance = super().__call__(*args, **kwargs)
                    cls._instance_registry[cls] = instance
        return cls._instance_registry[cls]
```

### 3. Singleton is controversial

Many developers consider Singleton an **anti-pattern** because:
- It introduces **global state** into your application
- It makes **unit testing** difficult (you can't easily swap implementations)
- It creates **hidden dependencies** between components

Alternatives include **dependency injection** and **module-level singletons** (Python modules are themselves singletons — they are imported once and cached).

---

## Alternative: Module-level Singleton

Python modules are **naturally singleton** — they are imported once and cached in `sys.modules`. You can exploit this for a simpler approach:

```python
# database_module.py
class _Database:
    def __init__(self):
        self.connected = False

    def connect(self):
        self.connected = True

database = _Database()  # This runs once at import time
```

Any code that imports `database` from this module gets the same instance — no metaclass required.

---

## Summary

| Concept | Detail |
|---------|--------|
| **What** | Ensures a class has exactly one instance |
| **Why** | Control access to shared resources (DB, logs, config) |
| **Python approach** | Metaclass with `__call__` override + instance registry |
| **`__call__`** | Runs every time `ClassName()` is called |
| **`__init__`** | Runs once when the class is defined |
| **Thread safety** | Use a lock for concurrent access |
| **Downside** | Global state, testing difficulty |
| **Simpler alternative** | Module-level singleton (imported once, cached) |
