# Algorithm Efficiency — Before (Inefficient) vs After (Efficient)

## Files

| File | Purpose |
|---|---|
| `algorithms_before.py` | O(n²) bubble sort, O(n×m) nested loop, O(n²) list lookup |
| `algorithms_after.py` | O(n log n) Timsort, O(n+m) dict index, O(n) set lookup |

## How to run

```bash
python algorithms_after.py
```

## What to observe

**Sorting:** Bubble sort is O(n²) — works for n=100 but quickly becomes
impractical. Timsort (Python's built-in `sorted()`) is O(n log n) and
handles 50,000 items in a fraction of a second.

**Matching:** The nested loop approach scans all users for each order
(O(n × m)). Building a dict index first reduces this to O(n + m) —
a ~1000x speedup at 50,000 items.

**Duplicates:** Using a list for `seen` means `item in seen` is O(n).
Using a set makes it O(1). At 50,000 items, the set version is
thousands of times faster.

## Key takeaway

Always consider algorithmic complexity. An algorithm that's "fast enough"
on small datasets can become the application's biggest bottleneck as
data grows. When possible, use built-in functions (sorted, dict, set)
which are implemented in C and use efficient algorithms.
