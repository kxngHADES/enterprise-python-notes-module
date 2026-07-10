# Behind the Scenes of Performance Bottlenecks

Before an application enters production, thorough discussions define what it
should do, how it will do it, and which third-party components it will interact
with. Developers build the application to complete tasks in the most efficient
manner possible — measured by **time to complete** and **resources consumed**.

But rarely does production match the design assumptions:

- Data grows orders of magnitude larger than expected
- Workloads differ significantly from those tested during development
- Environment side-effects (I/O contention, CPU throttling, network latency) degrade execution

The result: some workloads remain efficient; others become bottlenecks.
Identifying and fixing these is a normal, ongoing part of running any
enterprise application.

---

## Looking at the Causes of Performance Bottlenecks

Performance bottlenecks typically stem from one of four root causes:

```text
┌─────────────────────────────────────────────────────────┐
│              Performance Bottlenecks                     │
├─────────────┬──────────────┬───────────────┬────────────┤
│  Hardware   │    Design    │  Algorithm    │   Memory   │
│  Resources  │   Choices    │  Efficiency   │   Leaks    │
├─────────────┼──────────────┼───────────────┼────────────┤
│ Insufficient│ Repeated     │ O(n²) chosen  │ Dead       │
│ CPU/memory/ │ object       │ over O(n log  │ objects    │
│ I/O for     │ allocation   │ n) at scale   │ held by    │
│ actual load │ vs reuse     │               │ references │
└─────────────┴──────────────┴───────────────┴────────────┘
```

### 1. Not Enough Hardware Resources

Most initial bottlenecks are due to **poor capacity planning**:
- User base grows faster than projected
- Data volume exceeds storage/processing estimates
- Shared infrastructure (cloud tenants) causes resource contention

**Signs:**
- High CPU utilization under normal load
- Out-of-memory (OOM) kills
- Disk I/O wait times spike
- Network latency increases

**Mitigation:**
- Right-size instances based on actual usage patterns
- Implement auto-scaling for variable loads
- Use connection pooling to reduce per-request overhead

### 2. Incorrect Design Choices

As covered in Chapter 2 (Design Patterns), design choices directly impact
performance. A common anti-pattern: **repeated allocation of objects** when a
single shared object would suffice.

#### BEFORE — Repeated Allocation

```python
# Each iteration creates a new list — wasteful for large loops
def process_items_before(items: list[str]) -> list[str]:
    result = []
    for item in items:
        temp = []            # ← New list every iteration
        temp.append(item.upper())
        temp.append(item.lower())
        result.extend(temp)
    return result
```

#### AFTER — Reuse Single Object

```python
def process_items_after(items: list[str]) -> list[str]:
    """Reuse a single temporary list."""
    temp = []                # ← Allocated once
    result = []
    for item in items:
        temp.clear()
        temp.append(item.upper())
        temp.append(item.lower())
        result.extend(temp)
    return result
```

**Impact at scale:** For 1M items, the BEFORE version allocates 1M temporary
lists; the AFTER version allocates 1. The cost difference in both time and
GC pressure is substantial.

#### BEFORE — Creating Many Small Objects

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

def create_points_before(count: int) -> list:
    """Create many Point objects — each allocation has overhead."""
    return [Point(i, i * 2) for i in range(count)]

# Using tuples instead can be faster:
def create_points_after(count: int) -> list:
    """Use lightweight tuples instead of custom objects."""
    return [(i, i * 2) for i in range(count)]
```

### 3. Inefficient Algorithms

Choosing the wrong algorithm for the data size is a classic bottleneck.
An O(n²) algorithm that works fine on 100 items becomes unusable at 100,000
items.

#### Algorithm Complexity Comparison

| Algorithm | Complexity | 100 items | 10,000 items | 1,000,000 items |
|---|---|---|---|---|
| Bubble sort | O(n²) | 0.001s | 10s | ~28 hours |
| Timsort (built-in) | O(n log n) | 0.0001s | 0.01s | ~1.5s |

#### BEFORE — O(n²) Bubble Sort

```python
def sort_users_before(users: list[dict], key: str) -> list[dict]:
    """Bubble sort — O(n²). Fine for tiny lists, terrible at scale."""
    n = len(users)
    arr = users.copy()
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j][key] > arr[j + 1][key]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr
```

#### AFTER — O(n log n) Built-in Sort

```python
def sort_users_after(users: list[dict], key: str) -> list[dict]:
    """Use Python's built-in Timsort — O(n log n)."""
    return sorted(users, key=lambda u: u[key])
```

#### BEFORE — Nested Loop Lookup (O(n × m))

```python
def find_matching_before(users: list[dict], orders: list[dict]) -> list:
    """For each order, scan all users to find a match — O(n × m)."""
    matches = []
    for order in orders:
        for user in users:
            if user['id'] == order['user_id']:
                matches.append({**order, **user})
                break
    return matches
```

#### AFTER — Dict Lookup (O(n + m))

```python
def find_matching_after(users: list[dict], orders: list[dict]) -> list:
    """Index users by id first — O(n + m) total."""
    user_map = {u['id']: u for u in users}          # O(n)
    matches = []
    for order in orders:                             # O(m)
        if order['user_id'] in user_map:             # O(1)
            matches.append({**order, **user_map[order['user_id']]})
    return matches
```

### 4. Memory Leaks

Although Python has garbage collection, memory leaks are still possible.
Objects that are no longer needed can remain in memory because:

- A **global list/dict** accumulates entries over time (e.g., caching without eviction)
- **Closures** capture large objects that outlive their intended scope
- **Circular references** with `__del__` methods prevent the GC collector from cleaning up
- **Cached objects** are never invalidated

#### BEFORE — Memory Leak via Growing Cache

```python
# Global cache with no eviction — grows unbounded!
_cache = {}

def fetch_data_before(key: str) -> dict:
    """Fetch data, caching results forever."""
    if key not in _cache:
        # Simulating an expensive operation
        _cache[key] = {"id": key, "data": "x" * 1000}
    return _cache[key]

# Problem: If called with 1M unique keys over a day,
# _cache holds 1M entries until the process dies.
```

#### AFTER — Bounded Cache with Eviction

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def fetch_data_after(key: str) -> dict:
    """Fetch data with a bounded cache — oldest entries evicted."""
    return {"id": key, "data": "x" * 1000}
```

#### BEFORE — Closure Holding Large Objects

```python
def create_handlers_before():
    """Each handler closes over the entire 'event' object."""
    handlers = []
    for i in range(1000):
        event = {"id": i, "data": "x" * 10000}   # Large object
        handlers.append(lambda: process(event))   # Closure keeps a ref!
    return handlers
# Problem: All 1000 'event' objects remain in memory as long
# as any handler exists, because each lambda holds a reference.
```

#### AFTER — Bind Only What's Needed

```python
def create_handlers_after():
    """Only bind the minimum data needed."""
    handlers = []
    for i in range(1000):
        event_id = i  # Only what the handler actually needs
        handlers.append(lambda eid=event_id: process_by_id(eid))
    return handlers
# The large 'data' is not kept alive by the closures.
```

---

## Summary

| Cause | Symptom | Fix |
|---|---|---|
| **Hardware shortage** | High CPU/OOM/IO wait | Auto-scaling, right-sizing, pooling |
| **Repeated allocation** | High GC time, memory churn | Reuse objects, use lightweight types |
| **Inefficient algorithm** | Slow on large datasets | O(n log n) over O(n²); hash lookup over nested loops |
| **Memory leak** | Gradual memory growth | Bounded caches, avoid closures over large objects, `weakref` |

- Production workloads almost always differ from design assumptions
- Data grows → algorithms that were fast become slow
- Performance issues are normal; the key is knowing how to find and fix them
- Runnable examples are in the `code/` directory
