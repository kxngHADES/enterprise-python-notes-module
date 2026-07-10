"""
AFTER: Fixed memory leaks — bounded caches, minimal closures, weak references.
"""
import sys
import time
from functools import lru_cache


# ── Fix 1: Bounded Cache with LRU Eviction ───────────────

@lru_cache(maxsize=100)
def fetch_data_after(key: str) -> dict:
    """Fetch data with a bounded cache.

    When cache exceeds maxsize=100, the LEAST RECENTLY USED entry
    is evicted. Memory usage stays bounded.
    """
    return {
        "id": key,
        "data": "x" * 10000,
        "metadata": {"source": "database", "timestamp": time.time()},
    }


def cache_info_after():
    """Return cache hit/miss statistics."""
    return fetch_data_after.cache_info()


# ── Fix 2: Minimal Closure — Bind Only What's Needed ─────

def process_by_id(event_id: int) -> None:
    """Process an event by ID."""
    pass


def create_handlers_after(count: int) -> list:
    """Create handlers that only bind the event ID.

    The large 'data' field is NOT captured by the closure,
    so it can be garbage collected immediately.
    """
    handlers = []
    for i in range(count):
        event_id = i  # ← Only the ID, not the full event object
        handlers.append(lambda eid=event_id: process_by_id(eid))
    return handlers


# ── Fix 3: Avoid __del__ or Use weakref ──────────────────

import weakref


class NodeFixed:
    """Node without __del__ — cyclic GC can collect these."""

    def __init__(self, name: str):
        self.name = name
        self.parent_ref = None  # weakref instead of strong reference
        self.children = []

    def add_child(self, child: 'NodeFixed'):
        self.children.append(child)
        child.parent_ref = weakref.ref(self)  # ← Weak ref, no cycle!

    @property
    def parent(self):
        return self.parent_ref() if self.parent_ref else None


def create_acyclic_chain(count: int) -> NodeFixed:
    """Create a chain WITHOUT circular strong references.

    Uses weakref for the back-reference. The chain can be
    collected by reference counting alone.
    """
    root = NodeFixed("root")
    current = root
    for i in range(count):
        child = NodeFixed(f"node_{i}")
        current.add_child(child)
        current = child
    return root


if __name__ == "__main__":
    import gc
    from leak_before import (
        fetch_data_before,
        create_handlers_before,
        create_circular_leak,
        cache_size_before,
    )

    print("=== Memory Leak: Before vs After ===")
    print()

    # ── Cache comparison ──
    print("1. CACHE: Unbounded vs LRU-bounded (maxsize=100)")
    for i in range(200):
        fetch_data_before(f"key_{i}")
        fetch_data_after(f"key_{i}")

    info = cache_info_after()
    print(f"   Before cache size: {cache_size_before()}  (grows unbounded)")
    print(f"   After  cache size: {info.currsize} (bounded at 100)")
    print(f"   Cache hits: {info.hits}, misses: {info.misses}")
    print()

    # ── Closure comparison ──
    print("2. CLOSURES: Full objects vs minimal binding")
    handlers_before = create_handlers_before(1000)
    handlers_after = create_handlers_after(1000)

    # The before handlers keep 1000 large event objects alive
    # The after handlers only keep 1000 integers alive
    print(f"   Before: {len(handlers_before)} handlers, each captures ~10KB")
    print(f"   After:  {len(handlers_after)} handlers, each captures ~28 bytes (int)")
    print(f"   Memory difference: ~10MB vs ~28KB")
    print()

    # ── Circular reference comparison ──
    print("3. CIRCULAR REFS: __del__ cycle vs weakref acyclic")

    # Force collection to see that circular nodes persist
    gc.set_debug(gc.DEBUG_SAVEALL)

    # Create before chain and let it go out of scope
    root_before = create_circular_leak(1000)
    del root_before
    unreachable_before = gc.collect()
    print(f"   Before: {unreachable_before} objects collected by GC cycle")

    # Create after chain and let it go out of scope
    root_after = create_acyclic_chain(1000)
    del root_after
    unreachable_after = gc.collect()
    print(f"   After:  {unreachable_after} objects collected by GC cycle")
    print(f"   (With weakref, objects may be collected by refcounting)")

    gc.set_debug(0)
