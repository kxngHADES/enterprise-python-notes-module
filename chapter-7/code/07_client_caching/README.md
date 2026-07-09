# Client-Side Caching — No Cache vs With Cache

## Files

| File | Purpose |
|---|---|
| `before_app.py` | Flask app with NO cache headers (port 5000) |
| `after_app.py` | Flask app with cache headers (port 5001) |
| `test_cache.py` | Tests the cache headers of both apps |

## How to run

```bash
# Terminal 1: Start BEFORE app
python before_app.py

# Terminal 2: Start AFTER app
python after_app.py

# Terminal 3: Test cache headers
pip install flask
python test_cache.py 5000   # BEFORE — no cache headers
python test_cache.py 5001   # AFTER — cache headers set
```

## What to observe

**before_app.py:** No `Cache-Control` headers. Browser must re-fetch every
resource on every page load. Server generates every response from scratch.

**after_app.py:** `Cache-Control: public, max-age=300` on most routes.
Browser caches responses for 5 minutes. Repeat page loads are instant
(served from cache, zero server requests).

**/api/user/dashboard:** `Cache-Control: private, max-age=60` — only the
user's browser can cache it (no CDN/proxy caching).

## Key takeaway

Client-side caching dramatically reduces repeat page load times:
- App-wide: use `@app.after_request` for global cache headers
- Per-request: use `make_response()` to override for specific routes
- Public content: `public, max-age=N`
- Private content: `private, max-age=N`
- Static files: long `max-age` (1 year) with versioned URLs for cache busting
