"""
BEFORE: Memory leaks caused by unbounded caches and closure references.
"""
import sys
import time
from functools import wraps


# ── Leak 1: Unbounded Global Cache ───────────────────────

_cache = {}  # Never cleaned — grows forever!


def fetch_data_before(key: str) -> dict:
    """Fetch data with caching that never evicts.

    Each unique key adds an entry to _cache FOREVER.
    If called with 1M unique keys over a day, 1M entries accumulate.
    """
    if key not in _cache:
        # Simulate expensive operation
        _cache[key] = {
            "id": key,
            "data": "x" * 10000,  # 10KB per entry
            "metadata": {"source": "database", "timestamp": time.time()},
        }
    return _cache[key]


def cache_size_before() -> int:
    """Return the number of cached entries."""
    return len(_cache)


# ── Leak 2: Closure Holding Large Objects ────────────────

def process(event: dict) -> None:
    """Simulate processing an event."""
    pass


def create_handlers_before(count: int) -> list:
    """Create handlers that close over large event objects.

    Each lambda captures the entire 'event' object (10KB).
    All event objects stay in memory as long as any handler exists,
    even though the handler only needs the event ID.
    """
    handlers = []
    for i in range(count):
        event = {
            "id": i,
            "data": "x" * 10000,    # 10KB — captured by the lambda!
            "timestamp": time.time(),
        }
        handlers.append(lambda: process(event))  # Closes over 'event'
    return handlers


# ── Leak 3: Circular References with __del__ ─────────────

class Node:
    """A node that creates circular references.

    __del__ prevents the cyclic GC from collecting these.
    """

    def __init__(self, name: str):
        self.name = name
        self.parent = None
        self.children = []

    def add_child(self, child: 'Node'):
        self.children.append(child)
        child.parent = self  # ← Circular reference

    def __del__(self):
        pass  # ← Prevents cyclic GC from collecting


def create_circular_leak(count: int) -> Node:
    """Create a chain of nodes with circular references.

    Even after the root goes out of scope, the cycle prevents
    reference-counting-based collection.
    """
    root = Node("root")
    current = root
    for i in range(count):
        child = Node(f"node_{i}")
        current.add_child(child)
        current = child
    return root


if __name__ == "__main__":
    print("=== Memory Leak Examples ===")
    print("(Run 'python leak_after.py' to see the before/after comparison)\n")

    # Leak 1: Unbounded cache
    print("Leak 1: Unbounded cache")
    for i in range(100):
        fetch_data_before(f"key_{i}")
    print(f"  Cache size after 100 inserts: {cache_size_before()}")

    # Leak 2: Closure
    print("\nLeak 2: Closure holding large objects")
    handlers = create_handlers_before(1000)
    # Each handler holds a 10KB event object via closure
    handler_size = sys.getsizeof(handlers[0])
    print(f"  Created 1000 handlers, each ~{handler_size} bytes")
    print(f"  Total handlers: {len(handlers)}")

    # Leak 3: Circular references
    print("\nLeak 3: Circular references")
    root = create_circular_leak(1000)
    import gc
    gc.collect()  # Even GC may not collect these due to __del__
    print(f"  Created 1001 Node objects in a circular chain")
    print(f"  Root name: {root.name}")
    print(f"  Children count: {len(root.children)}")
