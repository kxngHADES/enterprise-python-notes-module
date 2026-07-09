# Excessive Includes — Before vs After

## Run

```bash
python before.py   # 12 includes — slow
python after.py    # 4 includes — fast
```

## What to observe

**Before:** 12 separate template files included. Each requires a disk read.
Total rendering time is 12× the disk I/O cost.

**After:** Consolidated into 4 includes. 3× fewer disk reads, faster rendering.

## Key takeaway

Modularity is good, but over-modularising templates hurts performance.
Group related template fragments into fewer files. Template caches have
depth limits — beyond that, performance degrades.
