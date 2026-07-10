"""
AFTER: Reuse a single object instead of allocating repeatedly.

The temp list is allocated ONCE and cleared on each iteration.
For 1M items, this saves ~999,999 allocations.
"""
import time


def process_items_after(items: list[str]) -> list[str]:
    """AFTER: Reuses a single temp list — allocated once, cleared each iteration.

    >>> items = ["hello", "world", "python"]
    >>> process_items_after(items)
    ['HELLO', 'hello', 'WORLD', 'world', 'PYTHON', 'python']
    """
    temp = []                          # ← Allocated ONCE
    result = []
    for item in items:
        temp.clear()
        temp.append(item.upper())
        temp.append(item.lower())
        result.extend(temp)
    return result


def process_items_after_list(items: list[str]) -> list[str]:
    """AFTER (alternative): Use list comprehension — avoids temp list entirely."""
    return [x for item in items for x in (item.upper(), item.lower())]


if __name__ == "__main__":
    # Verify correctness
    items = ["hello", "world", "python"]
    r1 = process_items_after(items)
    r2 = process_items_after_list(items)
    print(f"After (reuse):   {r1}")
    print(f"After (compr):   {r2}")
    print(f"Match:           {r1 == r2}")

    # Timing comparison (requires before module)
    from repeated_allocation_before import process_items_before

    for count in [10_000, 100_000, 1_000_000]:
        data = [f"item_{i}" for i in range(count)]

        start = time.perf_counter()
        r_before = process_items_before(data)
        t_before = time.perf_counter() - start

        start = time.perf_counter()
        r_after = process_items_after(data)
        t_after = time.perf_counter() - start

        start = time.perf_counter()
        r_comp = process_items_after_list(data)
        t_comp = time.perf_counter() - start

        print(f"\nItems: {count:,}")
        print(f"  Before (new list each):   {t_before:.4f}s")
        print(f"  After  (reuse one):       {t_after:.4f}s")
        print(f"  After  (list compreh):    {t_comp:.4f}s")
        print(f"  Speedup (reuse vs alloc): {t_before/t_after:.1f}x")
