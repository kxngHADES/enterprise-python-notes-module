# Memory Leaks — Before (Leaky) vs After (Fixed)

## Files

| File | Purpose |
|---|---|
| `leak_before.py` | Three memory leak examples: unbounded cache, closure over large objects, circular references with `__del__` |
| `leak_after.py` | Fixed versions: LRU-bounded cache, minimal closure binding, weak references |

## How to run

```bash
python leak_after.py
```

## Types of leaks demonstrated

### 1. Unbounded Cache (Leak 1)
**Before:** A global `_cache` dict that grows forever. Each new key adds an
entry that is never removed. Over days/weeks of runtime, this exhausts memory.

**After:** `@lru_cache(maxsize=100)` — when the cache exceeds 100 entries,
the least-recently-used entry is evicted. Memory stays bounded.

### 2. Closure Holding Large Objects (Leak 2)
**Before:** Each lambda closes over the full `event` dict (10KB). All 1000
events stay in memory as long as any handler exists, even though handlers
only need the event ID.

**After:** Each lambda only binds `event_id` (an integer). The large data
can be garbage collected immediately.

### 3. Circular References with `__del__` (Leak 3)
**Before:** A parent-child relationship creates a strong circular reference.
`__del__` methods prevent Python's cyclic GC from collecting them.

**After:** `weakref.ref()` for the parent back-reference breaks the cycle.
The cyclic GC can now collect the entire subgraph.

## Key takeaway

Python is garbage-collected, but memory leaks are still possible:
- Unbounded caches grow until OOM
- Closures keep objects alive longer than needed
- Circular references with `__del__` resist the cyclic GC

Use bounded caches, minimize closure captures, and use `weakref` to
break reference cycles.
