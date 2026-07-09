# JavaScript Bundling — Multiple Files vs Single Bundle

## Files

- `before.html` — 6 separate script tags (6 HTTP requests)
- `after.html` — 1 bundled script tag (1 HTTP request)
- `bundle_simulator.py` — performance comparison simulation

## Run

```bash
# Simulate the performance difference
python bundle_simulator.py
```

## What to observe

**Before:** 6 separate scripts = 6× latency overhead (DNS, TCP, TLS, round trip).
On high-latency networks, this adds significant delay.

**After:** 1 bundled script = 1× latency overhead. Same total file size,
but only 1 round trip. Cached on subsequent visits for near-instant load.

## Key takeaway

Bundling reduces HTTP request overhead. Use tools like Browserify, Webpack,
or Rollup to combine multiple JS files into one. First visit may be slightly
slower (larger single file), but cached subsequent visits are much faster.
