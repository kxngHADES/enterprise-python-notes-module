"""
BEFORE: Inefficient algorithms — O(n²) and O(n × m).

These work fine on small datasets but become unusable at scale.
"""
import time


def sort_users_bubble(users: list[dict], key: str) -> list[dict]:
    """Bubble sort — O(n²). Fine for n < 100, terrible for n > 10,000.

    >>> users = [{"name": "zoe"}, {"name": "alice"}, {"name": "bob"}]
    >>> sort_users_bubble(users, "name")
    [{'name': 'alice'}, {'name': 'bob'}, {'name': 'zoe'}]
    """
    n = len(users)
    arr = users.copy()
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j][key] > arr[j + 1][key]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr


def find_matching_nested(users: list[dict], orders: list[dict]) -> list[dict]:
    """Nested loop lookup — O(n × m).

    For each order, scan all users to find a match.
    >>> users = [{"id": 1, "name": "alice"}, {"id": 2, "name": "bob"}]
    >>> orders = [{"user_id": 2, "total": 50}, {"user_id": 1, "total": 30}]
    >>> result = find_matching_nested(users, orders)
    >>> len(result)
    2
    """
    matches = []
    for order in orders:
        for user in users:
            if user['id'] == order['user_id']:
                matches.append({**order, **user})
                break
    return matches


def find_duplicates_before(items: list[int]) -> list[int]:
    """Find duplicates — O(n²) due to 'in' on list.

    >>> find_duplicates_before([1, 2, 3, 2, 4, 3])
    [2, 3]
    """
    seen = []
    duplicates = []
    for item in items:
        if item in seen:       # O(n) lookup on list
            if item not in duplicates:
                duplicates.append(item)
        else:
            seen.append(item)
    return duplicates


if __name__ == "__main__":
    # Demonstrate correctness
    print("=== Correctness ===")
    users = [{"name": "zoe"}, {"name": "alice"}, {"name": "bob"}]
    sorted_users = sort_users_bubble(users, "name")
    print(f"Sorted: {[u['name'] for u in sorted_users]}")

    # Timing comparison for sorting
    print("\n=== Sort Timing ===")
    for count in [100, 1_000, 5_000]:
        data = [{"value": i, "name": f"user_{i}"} for i in range(count)]
        # Shuffle
        import random
        random.shuffle(data)

        start = time.perf_counter()
        # We only time small runs to avoid freezing
        if count <= 1000:
            sorted_data = sort_users_bubble(data, "name")
            t = time.perf_counter() - start
            print(f"Bubble sort {count:>5} items: {t:.4f}s")
        else:
            print(f"Bubble sort {count:>5} items: (too slow, skipping)")

    # Timing for nested loop vs dict lookup
    print("\n=== Nested Loop Timing ===")
    for user_count in [100, 1_000, 5_000]:
        users = [{"id": i, "name": f"user_{i}"} for i in range(user_count)]
        orders = [{"user_id": i % user_count, "total": i * 10}
                  for i in range(user_count)]

        start = time.perf_counter()
        matches = find_matching_nested(users, orders)
        t = time.perf_counter() - start
        print(f"Nested loop: {user_count:>5} users, "
              f"{user_count:>5} orders: {t:.4f}s ({len(matches)} matches)")
