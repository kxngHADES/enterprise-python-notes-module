# Simple Threading — Before vs After

## Run the examples

```bash
python before.py    # Sequential — one at a time
python after.py     # Concurrent — both at once
```

## What to observe

**Before:** Counter-2 doesn't start until Counter-1 is completely done.
Total time = sum of both (~4 seconds).

**After:** Both counters run simultaneously. Their output is interleaved.
Total time = max of both (~2.5 seconds).

## Key takeaway

Threading allows independent tasks to overlap, reducing total wall-clock time
for I/O-bound or waiting-heavy operations.
