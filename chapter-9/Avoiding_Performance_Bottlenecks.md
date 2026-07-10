# Avoiding Performance Bottlenecks

Knowing how to *find* bottlenecks is only half the battle. The other half
is knowing how to *prevent* them in the first place. This chapter covers
four key guidelines that help keep your application performant.

---

## 1. Choose the Correct Design Patterns

Design patterns directly impact performance. A pattern that creates
unnecessary objects will cause GC pressure; one that shares objects
will reduce allocation overhead.

### Singleton for Shared Resources

Objects like loggers, configuration managers, and connection pools
don't need to be instantiated multiple times. The **Singleton** pattern
ensures a single instance is reused across the entire application.

```python
# Singleton pattern for a logger
class Logger:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, name="app"):
        if not self._initialized:
            self.name = name
            self._initialized = True

    def log(self, message: str):
        print(f"[{self.name}] {message}")

# Usage — both variables point to the same instance
logger_a = Logger("app")
logger_b = Logger("app")
assert logger_a is logger_b  # Same object — no extra allocation
```

### Flyweight for Repeated Objects

When creating many similar objects, the **Flyweight** pattern shares
intrinsic state across instances:

```python
# Without flyweight — each character creates a new object
class Char:
    def __init__(self, char, font, size, bold):
        self.char = char
        self.font = font
        self.size = size
        self.bold = bold

# With flyweight — intrinsic state shared
class CharFlyweight:
    _cache = {}

    def __new__(cls, char: str):
        if char not in cls._cache:
            instance = super().__new__(cls)
            instance.char = char
            cls._cache[char] = instance
        return cls._cache[char]
```

---

## 2. Clean Up Objects as Soon as They Go Out of Scope

The most common memory leak in Python is **accumulating objects in a
list or dict and forgetting to remove them**.

### BEFORE — Accumulating References

```python
# request_tracker.py
_request_log = []  # Never cleaned!

def process_request(request_data: dict):
    """Process a request and log it forever."""
    result = {"input": request_data, "output": "processed"}
    _request_log.append(result)  ← Grows indefinitely
    return result["output"]
```

Over time, `_request_log` holds every request ever processed. If
your application handles 1M requests/day, that's 1M dicts held in
memory.

### AFTER — Clean Up or Use Bounded Structures

```python
from collections import deque

_request_log = deque(maxlen=1000)  # Only keep last 1000

def process_request(request_data: dict):
    result = {"input": request_data, "output": "processed"}
    _request_log.append(result)      # Oldest entry is auto-evicted
    return result["output"]
```

Other cleanup patterns:

```python
# 1. Use weak references for caches
import weakref
_cache = weakref.WeakValueDictionary()

# 2. Explicit cleanup in finally blocks
def process():
    resource = acquire_resource()
    try:
        use_resource(resource)
    finally:
        resource.release()  # Guaranteed cleanup

# 3. Context managers for automatic cleanup
def process():
    with open("file.txt") as f:   # Auto-closes
        data = f.read()
    # File is closed even if an exception occurs
```

---

## 3. Use Native Libraries

Python allows calling **native (C) extensions** that are compiled and
optimized for the machine they run on. These are dramatically faster
than equivalent pure-Python code.

### Examples

| Task | Pure Python | Native Library | Speedup |
|---|---|---|---|
| Array sum | `sum(list)` | `numpy.sum(array)` | ~50x |
| JSON parsing | `json.loads()` (pure) | `json.loads()` (C ext) | ~10x |
| String matching | manual loop | `re.search()` (C) | ~20x |
| Hashing | custom hash | `hashlib.pbkdf2_hmac()` (C) | ~100x |

### What NOT to Optimize

Don't rewrite everything in C. Use native libraries only for
**hot paths** — code that is called frequently and accounts for
a significant portion of execution time:

```python
# BAD: Optimizing a function called once at startup
@time_profile
def load_config():
    # This runs once — native vs pure doesn't matter
    pass

# GOOD: Optimizing a function called 1M times
@time_profile
def process_batch(items: list[dict]):
    # Hot path — use native libraries
    import numpy as np
    values = np.array([item['value'] for item in items])
    return np.mean(values)
```

---

## 4. Monitor the Garbage Collector

In high-allocation applications, the **garbage collector** itself can
become a bottleneck. Python's GC runs periodically to collect
circular references — and during a collection cycle, the entire
application pauses (the "stop-the-world" problem).

### Check GC Statistics

```python
import gc

# How many objects are the GC tracking?
print(f"GC Stats: {gc.get_stats()}")

# Current thresholds
print(f"Thresholds: {gc.get_threshold()}")
# Default: (700, 10, 10) — generation 0 collects at 700 allocations
```

### Profile GC Impact

```python
import gc
import time

gc.set_debug(gc.DEBUG_STATS)  # Log GC collections

def allocation_heavy():
    """Creates and discards many temporary objects."""
    for _ in range(100):
        cache = [{"id": i} for i in range(10000)]
    # After this function, most of these objects are garbage

start = time.perf_counter()
allocation_heavy()
gc.collect()  # Force a collection
print(f"Collection took: {time.perf_counter() - start:.4f}s")
```

### Tune GC for Your Workload

```python
import gc

# Increase threshold to reduce GC frequency (fewer, longer pauses)
gc.set_threshold(10000, 100, 100)

# Disable GC entirely if you use reference-counting patterns
# (only recommended if you have no circular references)
gc.disable()
```

### Monitor GC in Production

```python
import gc
import time

# Log GC collection events
gc.callbacks.append((
    lambda phase, info: print(
        f"GC {phase}: collected {info['collected']} objects "
        f"in {info['time']:.3f}s"
    )
))
```

---

## Summary

| Guideline | Problem | Solution |
|---|---|---|
| **Design patterns** | Unnecessary object allocation | Singleton, Flyweight, Object Pool |
| **Clean up objects** | Accumulated references → OOM | Bounded collections, `weakref`, context managers |
| **Native libraries** | Pure Python loops on hot paths | NumPy, C extensions, `hashlib`, built-in functions |
| **Monitor GC** | Stop-the-world pauses from collections | Tune thresholds, track stats, optimize allocation patterns |

- Prevention is better than debugging — apply these guidelines from the start
- Profile before optimizing: don't guess where the bottleneck is
- Runnable examples are in the `code/` directory
