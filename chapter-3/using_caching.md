# Utilizing Caching

Caching is the practice of storing the result of an expensive operation so that future requests for the same data can be served faster. In database-heavy applications, caching can reduce response times from hundreds of milliseconds to single-digit milliseconds.

However, caching introduces **complexity**: stale data, invalidation logic, and the dog-pile effect. A well-designed cache strategy considers **data volatility**, **access patterns**, and **consistency requirements**.

---

## Levels of Caching

Caching can happen at multiple layers. The closer to the user, the faster the response; the closer to the database, the easier consistency is to maintain.

```
User Request
    |
    ├── Browser Cache (HTTP headers)
    ├── CDN Cache (static assets)
    ├── Application Cache (Redis / Memcached)
    ├── ORM Identity Map (SQLAlchemy Session)
    ├── Database Buffer Cache (shared_buffers)
    └── Disk (actual table storage)
```

---

## Caching at the Database Level

The database itself provides several caching mechanisms, often with zero application code changes.

### Buffer Cache (shared_buffers)

PostgreSQL and MySQL keep recently accessed data pages in memory. If a query requests a row that is already in the buffer cache, the database avoids a disk read.

```sql
-- PostgreSQL: check buffer cache hit ratio
SELECT
    'buffer hit' AS type,
    SUM(blks_hit) AS blocks
FROM pg_stat_database
UNION ALL
SELECT
    'buffer read',
    SUM(blks_read)
FROM pg_stat_database;
```

A hit ratio above 99% means the buffer cache is well-sized; below 95% may indicate a need for more `shared_buffers`.

### Materialized Views

A **materialized view** stores the result of a query as a physical table. It is useful for expensive aggregations that do not need real-time freshness.

```sql
CREATE MATERIALIZED VIEW daily_bug_summary AS
SELECT
    DATE(reported_at) AS day,
    severity,
    COUNT(*) AS count
FROM bugs
GROUP BY DATE(reported_at), severity;

-- Refresh on demand (can be scheduled)
REFRESH MATERIALIZED VIEW daily_bug_summary;
```

From Python:

```python
from sqlalchemy import text

with engine.connect() as conn:
    conn.execute(text("REFRESH MATERIALIZED VIEW daily_bug_summary"))
    conn.commit()
```

### Index-Only Scans

If all columns requested by a query are present in the index, the database never touches the table heap — the index itself acts as a cache.

```sql
-- If email is indexed and we only select email and id:
SELECT id, email FROM users WHERE email = 'alice@example.com';
-- No table heap access needed — index-only scan.
```

### Replicas as Read Cache

Offload read traffic to replica databases. The primary handles writes; replicas serve reads — often with slight replication lag.

```python
from sqlalchemy import create_engine

primary = create_engine("postgresql://.../bugzot?application_name=primary")
replica = create_engine("postgresql://.../bugzot?application_name=replica")

def get_user(user_id):
    # Writes go to primary, reads go to replica
    with replica.connect() as conn:
        return conn.execute(
            text("SELECT * FROM users WHERE id = :id"), {"id": user_id}
        ).fetchone()
```

---

## Caching at the Application Level (Block Level)

Application-level caching stores serialised Python objects or rendered data in a fast key-value store like **Redis** or **Memcached**.

### Basic Redis Cache Example

```python
import json
import redis
from sqlalchemy import create_engine, text

redis_client = redis.Redis(host="localhost", port=6379, db=0)
engine = create_engine("postgresql://user:pass@localhost/bugzot")


def get_user_cached(user_id):
    cache_key = f"user:{user_id}"

    # 1. Try cache first
    cached = redis_client.get(cache_key)
    if cached is not None:
        print("  [CACHE HIT]")
        return json.loads(cached)

    # 2. Cache miss — query database
    print("  [CACHE MISS]")
    with engine.connect() as conn:
        row = conn.execute(
            text("SELECT id, username, email FROM users WHERE id = :id"),
            {"id": user_id},
        ).fetchone()

    if row is None:
        return None

    user = {"id": row[0], "username": row[1], "email": row[2]}

    # 3. Store in cache with a TTL (300 seconds)
    redis_client.setex(cache_key, 300, json.dumps(user))
    return user
```

### Cache-Aside Pattern

The pattern above is called **cache-aside** (or lazy population):

1. Check cache.
2. On hit — return.
3. On miss — query DB, populate cache, return.

### Write-Through Cache

Update the cache whenever the database is written:

```python
def update_user(user_id, new_email):
    # 1. Update database
    with engine.connect() as conn:
        conn.execute(
            text("UPDATE users SET email = :email WHERE id = :id"),
            {"email": new_email, "id": user_id},
        )
        conn.commit()

    # 2. Update cache (or invalidate)
    cache_key = f"user:{user_id}"
    cached = redis_client.get(cache_key)
    if cached:
        user = json.loads(cached)
        user["email"] = new_email
        redis_client.setex(cache_key, 300, json.dumps(user))
```

### Invalidation Strategies

| Strategy | How | Best For |
|----------|-----|----------|
| **TTL** | Data expires after a fixed time | Semi-static data (user preferences) |
| **Write-through** | Cache updated on every write | High-read, low-write data |
| **Write-behind** | Async update after write | High-write volume, eventual consistency OK |
| **Event-driven** | Invalidate on DB change (trigger/CDC) | Complex invalidation rules |
| **Manual** | Explicit `del cache[key]` in code | Predictable update paths |

### SQLAlchemy Identity Map

SQLAlchemy's **Session** acts as a write-behind cache. Within one session, querying the same row twice returns the same Python object — the second query is served from the identity map, not the database.

```python
session = Session()

user_a = session.query(User).filter_by(id=42).one()  # SQL executed
user_b = session.query(User).filter_by(id=42).one()  # Same object, no SQL!

print(user_a is user_b)  # True
```

This is **transaction-scoped caching only** — once the session closes, the identity map is discarded.

### Dog-Pile Effect

When a cached item expires and many concurrent requests all miss, they all hit the backend simultaneously — potentially overwhelming it.

**Mitigation — lock-based regeneration:**

```python
import threading

cache_lock = threading.Lock()

def get_expensive_data():
    cache_key = "expensive:summary"

    # 1. Optimistic cache check
    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    # 2. Acquire lock — only one thread regenerates
    with cache_lock:
        # Double-check after acquiring lock
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

        # Regenerate (expensive operation)
        data = compute_expensive_summary()
        redis_client.setex(cache_key, 600, json.dumps(data))
        return data
```

Alternative: **stale-while-revalidate** — serve the stale cached value while asynchronously refreshing the cache in the background.

---

## User-Level Caching

Cache data that is **specific to a user** and **changes infrequently**.

### Common User-Level Cache Keys

```
user:{user_id}:profile
user:{user_id}:permissions
user:{user_id}:preferences
user:{user_id}:feature_flags
```

### Example: Caching Role Permissions

```python
import json
import redis
from sqlalchemy import create_engine, text

redis_client = redis.Redis(host="localhost", port=6379, db=0)
engine = create_engine("postgresql://user:pass@localhost/bugzot")


def get_user_permissions(user_id):
    """Return a set of permission strings for the given user."""
    cache_key = f"user:{user_id}:permissions"

    # Check cache
    cached = redis_client.get(cache_key)
    if cached:
        return set(json.loads(cached))

    # Query — user → role → permissions
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT rp.permission
                FROM users u
                JOIN roles r ON r.id = u.role_id
                JOIN role_permissions rp ON rp.role_id = r.id
                WHERE u.id = :uid
            """),
            {"uid": user_id},
        )
        permissions = {row[0] for row in result}

    # Cache for 10 minutes
    redis_client.setex(cache_key, 600, json.dumps(list(permissions)))
    return permissions
```

### Session-Level Caching

For data needed only within a single HTTP request, store it in the web session dictionary:

```python
# Flask-style example
from flask import session, g

def get_current_user():
    if "user_id" not in session:
        return None

    # g is request-scoped — cached for the duration of one request
    if not hasattr(g, "current_user"):
        user_id = session["user_id"]
        g.current_user = db_session.query(User).get(user_id)

    return g.current_user
```

### Threshold-Based Caching

Only cache data that is accessed frequently enough to justify the overhead:

```python
from collections import Counter

access_counter = Counter()

def get_user_profile(user_id):
    access_counter[user_id] += 1

    # Only cache users accessed more than 10 times
    if access_counter[user_id] > 10:
        cache_key = f"user:{user_id}:profile"
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

    # Fetch from DB
    profile = db_session.query(User).get(user_id)

    if access_counter[user_id] > 10:
        redis_client.setex(cache_key, 600, json.dumps(profile.to_dict()))

    return profile
```

---

## Summary

| Cache Layer | Latency | Consistency | Complexity |
|-------------|---------|-------------|------------|
| **Database buffer** | ~1 ms | Strong (same DB) | None (built-in) |
| **Materialized view** | ~1–5 ms | Tunable (refresh schedule) | Low |
| **ORM identity map** | ~0 ms (in-memory) | Strong (per session) | None (automatic) |
| **Redis / Memcached** | ~0.5–2 ms | Weak (TTL / eventual) | Medium |
| **Web session** | ~0 ms (per request) | Strong (per request) | Low |

### Rules of Thumb

1. **Let the database do its job first** — tune `shared_buffers`, add indexes, use materialized views before adding Redis.
2. **Cache at the right layer** — application cache for cross-request data; session cache for single-request data.
3. **Always set a TTL** — without one, stale data lives forever.
4. **Instrument your cache** — track hit/miss ratios. A hit rate below 80% means the cache is not helping.
5. **Invalidate explicitly** — if you can predict when data changes, invalidate the specific key rather than waiting for TTL expiry.
6. **Beware of cache poisoning** — never cache per-user data in a shared key that could serve another user's data.
