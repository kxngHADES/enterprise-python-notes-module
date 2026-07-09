# Reverse Proxy — Flask Dev Server vs Gunicorn + Nginx

## Files

| File | Purpose |
|---|---|
| `before_flask_dev.py` | Flask dev server — single-threaded, no caching (port 5000) |
| `after_gunicorn_app.py` | Flask app designed for Gunicorn workers (port 8000) |
| `nginx.conf` | Nginx config — reverse proxy, caching, static files |
| `benchmark.py` | Compare throughput of both setups |
| `static/style.css` | Sample static file for testing |

## How to run

### Before: Flask dev server

```bash
pip install flask
python before_flask_dev.py
# Visit http://localhost:5000
```

### After: Gunicorn + Nginx (Linux/macOS with Nginx installed)

```bash
pip install flask gunicorn

# 1. Start 4 Gunicorn workers (internal only)
gunicorn -w 4 -b 127.0.0.1:8000 after_gunicorn_app:app &

# 2. Copy nginx.conf to Nginx config and restart
#    (see comments in nginx.conf)

# 3. Visit http://localhost (Nginx proxies to Gunicorn)
```

### Benchmark

```bash
# Start one or both servers, then:
python benchmark.py
```

## What to observe

**before_flask_dev.py:** Single-threaded — one slow request blocks all others.
No caching. Static files served through Python (slow).

**after_gunicorn_app.py + nginx.conf:** 4 workers handle requests concurrently.
Nginx caches `/slow` responses. Static files served directly by Nginx.

## Key takeaway

A reverse proxy (Nginx) in front of your Python app offloads:
- Static file serving (10,000+ req/s vs ~500 req/s via Python)
- Response caching (dramatic load reduction)
- SSL termination (no Python crypto overhead)
- Connection queueing (handle thousands without app changes)

The app only deals with what it's good at: dynamic request processing.
