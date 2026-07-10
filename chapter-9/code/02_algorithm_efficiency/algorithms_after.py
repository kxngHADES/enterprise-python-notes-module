"""
AFTER: Efficient algorithms — O(n log n) and O(n + m).

Uses Python's built-in Timsort, dict lookups, and set operations.
"""
import time


def sort_users_efficient(users: list[dict], key: str) -> list[dict]:
    """Python's built-in sorted() — O(n log n) Timsort.

    >>> users = [{"name": "zoe"}, {"name": "alice"}, {"name": "bob"}]
    >>> sort_users_efficient(users, "name")
    [{'name': 'alice'}, {'name': 'bob'}, {'name': 'zoe'}]
    """
    return sorted(users, key=lambda u: u[key])


def find_matching_dict(users: list[dict], orders: list[dict]) -> list[dict]:
    """Dict index lookup — O(n + m).

    Build a hash index of users (O(n)), then look up each order (O(m)).
    >>> users = [{"id": 1, "name": "alice"}, {"id": 2, "name": "bob"}]
    >>> orders = [{"user_id": 2, "total": 50}, {"user_id": 1, "total": 30}]
    >>> result = find_matching_dict(users, orders)
    >>> len(result)
    2
    """
    user_map = {u['id']: u for u in users}           # O(n) — hash index
    matches = []
    for order in orders:                              # O(m)
        uid = order['user_id']
        if uid in user_map:                           # O(1) — hash lookup
            matches.append({**order, **user_map[uid]})
    return matches


def find_duplicates_after(items: list[int]) -> list[int]:
    """Find duplicates — O(n) using set.

    >>> find_duplicates_after([1, 2, 3, 2, 4, 3])
    [2, 3]
    """
    seen = set()
    duplicates = set()
    for item in items:
        if item in seen:      # O(1) — hash lookup
            duplicates.add(item)
        else:
            seen.add(item)
    return list(duplicates)


if __name__ == "__main__":
    from algorithms_before import (
        sort_users_bubble,
        find_matching_nested,
        find_duplicates_before,
    )
    import random

    # Compare sorting
    print("=== Sort: Bubble (O(n²)) vs Built-in (O(n log n)) ===")
    for count in [100, 1_000, 10_000, 50_000]:
        data = [{"value": i, "name": f"user_{i}"} for i in range(count)]
        random.shuffle(data)

        # Bubble (only for small n)
        if count <= 1000:
            d1 = data.copy()
            start = time.perf_counter()
            sort_users_bubble(d1, "value")
            t_bubble = time.perf_counter() - start
        else:
            t_bubble = float('inf')

        # Built-in sort
        d2 = data.copy()
        start = time.perf_counter()
        sort_users_efficient(d2, "value")
        t_efficient = time.perf_counter() - start

        bubble_str = f"{t_bubble:.4f}s" if t_bubble != float('inf') else "N/A     "
        print(f"  {count:>6} items: Bubble={bubble_str}  "
              f"TimSort={t_efficient:.4f}s")

    # Compare matching
    print("\n=== Matching: Nested Loop (O(n×m)) vs Dict Index (O(n+m)) ===")
    for count in [100, 1_000, 10_000, 50_000]:
        users = [{"id": i, "name": f"user_{i}"} for i in range(count)]
        orders = [{"user_id": i % count, "total": i * 10}
                  for i in range(count)]

        u1, o1 = users.copy(), orders.copy()
        start = time.perf_counter()
        find_matching_nested(u1, o1)
        t_nested = time.perf_counter() - start

        u2, o2 = users.copy(), orders.copy()
        start = time.perf_counter()
        find_matching_dict(u2, o2)
        t_dict = time.perf_counter() - start

        print(f"  {count:>6} items: Nested={t_nested:.4f}s  "
              f"Dict={t_dict:.4f}s  Speedup={t_nested/t_dict:.1f}x")

    # Compare duplicate finding
    print("\n=== Duplicates: List 'in' (O(n²)) vs Set (O(n)) ===")
    for count in [100, 1_000, 10_000, 50_000]:
        half = count // 2
        items = list(range(half)) * 2 + [count]
        random.shuffle(items)

        start = time.perf_counter()
        find_duplicates_before(items)
        t_list = time.perf_counter() - start

        start = time.perf_counter()
        find_duplicates_after(items)
        t_set = time.perf_counter() - start

        print(f"  {count:>6} items: List-in={t_list:.4f}s  "
              f"Set={t_set:.4f}s  Speedup={t_list/t_set:.1f}x")
