# Serial Loading — @import vs <link>

## Run

```bash
python before.py   # @import — sequential, 6x slower
python after.py    # <link> — parallel, 1x slowest file
```

## What to observe

**Before:** Each CSS file using `@import` loads one after another.
6 files × 100ms = 600ms total.

**After:** Each CSS file using `<link>` loads simultaneously.
6 files in parallel = ~120ms total (time of the slowest).

## Key takeaway

Always use `<link rel="stylesheet">` instead of `@import`.
Modern browsers download multiple `<link>` stylesheets in parallel,
while `@import` forces sequential loading.
