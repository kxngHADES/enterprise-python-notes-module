# URL Loader — Sequential vs Multiprocess

## Run the examples

```bash
python before.py    # Sequential — one URL at a time
python after.py     # Parallel — all URLs at once (multiprocessing)
```

## What to observe

**Before:** Each URL is fetched one after another. Total time is the sum of
all individual fetch times (~8-12 seconds).

**After:** All URLs are fetched simultaneously in separate OS processes.
Total time is roughly the time of the slowest single fetch (~2-4 seconds).

## Key takeaway

Network I/O is the bottleneck here, not CPU. By running fetches in parallel
processes, we overlap the waiting time and dramatically reduce total time.
