"""
BEFORE: Repeated object allocation in loops.

Each iteration creates a new temporary list. For large datasets,
this creates massive GC pressure and allocates unnecessary memory.
"""
import time


def process_items_before(items: list[str]) -> list[str]:
    """BEFORE: Allocates a new temp list for every item.

    >>> items = ["hello", "world", "python"]
    >>> process_items_before(items)
    ['HELLO', 'hello', 'WORLD', 'world', 'PYTHON', 'python']
    """
    result = []
    for item in items:
        temp = []                      # ← New list EACH iteration
        temp.append(item.upper())
        temp.append(item.lower())
        result.extend(temp)
    return result


class Point:
    """Custom class with allocation overhead."""

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y


def create_points_before(count: int) -> list:
    """BEFORE: Creates many Point objects — each has __init__ overhead."""
    return [Point(i, i * 2) for i in range(count)]


def create_points_after(count: int) -> list:
    """AFTER: Uses lightweight tuples — no class overhead."""
    return [(i, i * 2) for i in range(count)]


if __name__ == "__main__":
    # Demonstrate the allocation difference
    small = ["item"] * 10
    result = process_items_before(small)
    print(f"Input: {small}")
    print(f"Output: {result}")

    # Timing comparison for point creation
    for count in [100_000, 500_000]:
        start = time.perf_counter()
        pts = create_points_before(count)
        t1 = time.perf_counter() - start

        start = time.perf_counter()
        pts = create_points_after(count)
        t2 = time.perf_counter() - start

        print(f"\nPoints: {count:,}")
        print(f"  Point class: {t1:.3f}s")
        print(f"  Tuple:       {t2:.3f}s")
        print(f"  Speedup:     {t1/t2:.1f}x")
