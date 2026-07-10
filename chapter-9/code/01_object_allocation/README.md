# Repeated Object Allocation — Before vs After

## Files

| File | Purpose |
|---|---|
| `repeated_allocation_before.py` | Allocates new temp list per iteration; Point class vs tuple |
| `repeated_allocation_after.py` | Reuses single temp list; list comprehension alternative |

## How to run

```bash
# Run the after module (imports before for comparison)
python repeated_allocation_after.py
```

## What to observe

**process_items_before():** Creates a new `temp = []` list for every item in
the input. For 1M items, that's 1M list allocations. Each triggers GC work.

**process_items_after():** Allocates `temp = []` once, then `temp.clear()` on
each iteration. One allocation total. Significant speedup at scale.

**process_items_after_list():** Uses a nested list comprehension — no temp
variable at all. Often the fastest approach.

**Point class vs tuple:** Custom `__init__` methods have overhead. Tuples are
lightweight and faster to create in bulk.

## Key takeaway

Small allocation decisions matter at scale. Reuse objects when possible,
prefer built-in lightweight types (tuples, namedtuples) over custom classes
for simple data carriers, and use comprehensions instead of manual loops.
