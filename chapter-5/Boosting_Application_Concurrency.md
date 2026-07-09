# Boosting the Application Concurrency

## Overview — Why the Built-in Server Isn't Enough

Frameworks like Flask, Django, and FastAPI ship with a development server.
These are convenient for development but **not designed for production**:

```python
# Flask development server — single-threaded by default
from flask import Flask
app = Flask(__name__)

@app.route("/")
def home():
    return "Hello, World!"

# DO NOT use this in production:
app.run(debug=True)  # Single-threaded, blocks on one request at a time
```

### What a Web Application Server Handles

| Responsibility | Description | Impact |
|---|---|---|
| Handling incoming requests | Accept, queue, process, reject | Core job but resource-intensive |
| Serving static resources | CSS, JS, images | Wastes app CPU on non-dynamic work |
| Handling encryption | SSL/TLS termination | CPU-intensive crypto per connection |

**The solution:** Offload everything except dynamic request processing to a
**reverse proxy**.

---

## Running Behind a Reverse Proxy

![Reverse Proxy Architecture](figures/running_behind_reverse_proxy_figure.png)

### What Is a Reverse Proxy?

A **reverse proxy** sits between clients and your application server. It:

1. Receives the client request
2. Inspects it (based on rules)
3. Forwards it to the appropriate backend application
4. Receives the backend response
5. Relays the response back to the client

```text
Client ──→ Reverse Proxy ──→ Backend App
                │                    │
                │  Intercepts,       │  Processes the request
                │  caches, filters,  │  (no SSL, no static files,
                │  load balances     │  no connection management)
                │                    │
                └────────←───────────┘
```

### Nginx as a Reverse Proxy — Example Config

```nginx
# nginx.conf — reverse proxy in front of a Python web app

upstream app_servers {
    server 127.0.0.1:8000;   # Gunicorn / uWSGI worker 1
    server 127.0.0.1:8001;   # Gunicorn / uWSGI worker 2
    server 127.0.0.1:8002;   # Gunicorn / uWSGI worker 3
}

server {
    listen 80;
    server_name example.com;

    # 1. Serve static files directly (never hits the Python app)
    location /static/ {
        alias /var/www/example/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # 2. Cache certain responses
    location /api/public/ {
        proxy_cache my_cache;
        proxy_cache_valid 200 10m;
        proxy_pass http://app_servers;
    }

    # 3. Everything else → reverse proxy to the app
    location / {
        proxy_pass http://app_servers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;

        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

**What this config achieves:**
- Static files served directly by Nginx (no Python process involved)
- Public API responses cached for 10 minutes
- Three backend workers share the dynamic load
- Client IP is forwarded via `X-Real-IP` header

---

## Benefits of a Reverse Proxy

### 1. Improved Security

The application runs behind a firewall — clients cannot access it directly.

```text
Before (no reverse proxy):
    Attacker ──→ App:8000 (direct access)
                └── Full attack surface: SQL injection, path traversal, DDoS

After (with reverse proxy):
    Attacker ──→ Nginx:80 ──→ App:8000 (internal only)
                └── Nginx filters: rate limiting, IP blacklist,
                    request size limits, DDoS protection
```

**Additional security features provided by reverse proxies:**
- **SSL/TLS termination** — Nginx handles HTTPS, app handles plain HTTP
- **Rate limiting** — `limit_req_zone` in Nginx limits requests per IP
- **Request filtering** — block malicious patterns before they reach the app
- **DDoS protection** — connection queue absorbs attack spikes

```nginx
# Rate limiting in Nginx
limit_req_zone $binary_remote_addr zone=mylimit:10m rate=10r/s;

server {
    location /login/ {
        limit_req zone=mylimit burst=20 nodelay;
        proxy_pass http://app_servers;
    }
}
```

### 2. Improved Connection Handling

Modern browsers open **6+ parallel connections** per domain to speed up page loads.
Without a reverse proxy, the app must manage all these connections itself.

```text
Browser ──→ Connection 1 ──→ App
         ──→ Connection 2 ──→ App    ← App manages 6 connection states
         ──→ Connection 3 ──→ App
         ──→ Connection 4 ──→ App
         ──→ Connection 5 ──→ App
         ──→ Connection 6 ──→ App

With reverse proxy:
Browser ──→ Connection 1 ──→ Nginx ──→ App (1 connection)
         ──→ Connection 2 ──→ Nginx ──→ App
         ──→ ...                          ← Nginx queues, App sees 1 at a time
```

Nginx (or HAProxy) can handle **tens of thousands** of simultaneous connections
with minimal resource usage. The app only sees one connection at a time from the
proxy.

### 3. Resource Caching

When the same resource is requested repeatedly, the reverse proxy can **cache**
the response and serve it without contacting the app.

```python
# Without caching: app regenerates the response every time
# With caching: reverse proxy serves the cached version

# Example: expensive API endpoint
@app.route("/api/report/daily")
def daily_report():
    # This takes 5 seconds to generate
    data = generate_complex_report()
    return jsonify(data)

# With Nginx proxy_cache, this endpoint is hit once per 10 minutes
# instead of once per request → 1000x load reduction
```

```nginx
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=mycache:10m;

server {
    location /api/report/ {
        proxy_cache mycache;
        proxy_cache_valid 200 10m;
        proxy_pass http://app_servers;
    }
}
```

**Cache strategies:**

| Strategy | How It Works | Use Case |
|---|---|---|
| **TTL-based** | Cache for N seconds/minutes | Public API responses, blog posts |
| **Key-based** | Cache by URL + params | Search results, product listings |
| **Stale-while-revalidate** | Serve stale cache while refreshing in background | News sites, dashboards |
| **Cache invalidation** | Purge cache when data changes | CMS after publishing |

### 4. Serving Static Resources

Python is **terrible** at serving static files. Each request requires the full
WSGI/ASGI stack. Nginx (or Caddy, Apache) serves static files at **10,000+ req/s**
with microsecond latency.

```text
Python serving static files:
    Request → WSGI → Python process → File read → Response
    Latency: ~10-50ms per file
    Throughput: ~500 req/s

Nginx serving static files:
    Request → Kernel sendfile() → Response (zero-copy)
    Latency: ~1-2ms per file
    Throughput: ~10,000+ req/s
```

```nginx
# Nginx serves /static/* without ever touching Python
location /static/ {
    alias /var/www/myapp/static/;
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

---

## Real-World Case: Flask + Gunicorn + Nginx

### Before (No Reverse Proxy)

```python
# app.py — Flask development server, NOT production-ready
from flask import Flask, send_file
import os

app = Flask(__name__)

@app.route("/")
def home():
    return "<h1>Home</h1>"

@app.route("/static/<path:path>")
def static_file(path):
    # Flask reads and serves the file — slow
    return send_file(os.path.join("static", path))

# Runs on http://localhost:5000 directly
# Single-threaded, no caching, serves everything itself
app.run(host="0.0.0.0", port=5000)
```

**Problems:**
- Single-threaded → one request blocks all others
- Serves static files through Python → 10× slower than Nginx
- No caching → every request hits the app
- No SSL → must handle HTTPS manually

### After (Gunicorn + Nginx)

```python
# app.py — stripped down, no static file serving, no SSL
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "Hello from Gunicorn!"})

# Run with: gunicorn -w 4 -b 127.0.0.1:8000 app:app
# 4 workers, listens on internal port 8000 only
```

```nginx
# /etc/nginx/sites-available/myapp
upstream flask_app {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
}

server {
    listen 80;
    server_name example.com;

    # Static files — served by Nginx directly
    location /static/ {
        alias /var/www/myapp/static/;
        expires 30d;
    }

    # Everything else → reverse proxy to Flask workers
    location / {
        proxy_pass http://flask_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

**To run the production setup:**

```bash
# Install
pip install gunicorn flask
sudo apt install nginx

# Start 4 Gunicorn workers (internal only)
gunicorn -w 4 -b 127.0.0.1:8000 app:app &

# Nginx handles ports 80/443, static files, caching, SSL
sudo systemctl start nginx
```

**Improvements:**
- 4 Gunicorn workers → handles 4× more concurrent requests
- Nginx serves static files at 10,000+ req/s
- Nginx handles SSL termination
- Nginx caches responses
- App runs on internal port (not directly accessible)

---

## Real-World Case: Cloudflare CDN

**Cloudflare** is the world's largest reverse proxy network. Websites route
traffic through Cloudflare, which provides:

1. **DDoS protection** — absorbs massive attacks before they reach the origin
2. **Global caching** — static assets cached in 300+ data centers worldwide
3. **SSL/TLS** — automatic certificate management
4. **Rate limiting** — per-IP throttling
5. **Bot mitigation** — blocks malicious automated traffic

```text
Without Cloudflare:
    Attacker ──→ Origin Server (direct, unprotected)

With Cloudflare:
    Attacker ──→ Cloudflare Edge ──→ Origin Server
                │                       │
                │ DDoS mitigation       │ Only clean traffic
                │ Global cache          │ passes through
                │ SSL termination       │
                │ Rate limiting         │
                │ Bot filtering         │
```

Cloudflare alone can reduce origin server load by **60-80%** through caching
and threat mitigation — all without any application code changes.

---

## Summary

- **Development servers are not production-ready** — they lack connection
  handling, caching, security, and static file performance
- A **reverse proxy** (Nginx, HAProxy, Caddy, Cloudflare) sits in front of
  the application and offloads critical responsibilities
- **Security:** App runs behind a firewall; SSL terminated at proxy; rate
  limiting and DDoS protection at the edge
- **Connection handling:** Proxy queues thousands of connections; app sees
  a manageable number
- **Caching:** Repeated responses served from proxy cache — dramatic load
  reduction on the app
- **Static files:** Nginx serves static content 20× faster than Python
- **Production stack:** Flask/Django/FastAPI → Gunicorn/uWSGI → Nginx → Client
- Runnable code examples are in the `code/` directory
