# Building for Large-Scale Database Operations

## Database and object relational mappers

- **ORM (Object Relational Mapper)** — maps database tables to classes and rows to objects, keeping code style consistent with the OOP model used throughout the application
- **Popular Python ORMs:** Django ORM (tightly coupled to Django), SQLAlchemy (standalone toolkit, framework-agnostic), Peewee (lightweight)
- **Abstraction from vendor-specific SQL:** ORMs handle differences between PostgreSQL, MySQL, SQLite, etc.; switching databases often only requires changing the connection URI
- **Reduces repetitive SQL:** ORM provides method-based abstractions over SQL commands; generates SQL on the fly, reducing handwritten SQL and the errors that come with it
- **Increased maintainability:** database model defined once in one place; changes propagate across the whole application automatically
- **Increased productivity:** developers focus on application architecture rather than constructing raw SQL queries or tracking vendor idiosyncrasies

### Setting up SQLAlchemy

```python
# Requires: pip install sqlalchemy psycopg2-binary
# Python 3.12+ — use `venv` (built-in), not `virtualenv`

# On the command line:
# python -m venv .venv
# .venv\Scripts\activate  (Windows)
# source .venv/bin/activate  (macOS/Linux)
# pip install sqlalchemy psycopg2-binary

from sqlalchemy import create_engine, text

# Connection URI format:
# dialect+driver://user:password@host:port/dbname
engine = create_engine("postgresql+psycopg2://user:pass@localhost:5432/mydb", echo=True)

# Test connection
with engine.connect() as conn:
    result = conn.execute(text("SELECT version();"))
    print(result.scalar())
```

- `create_engine()` is the central entry point; `echo=True` logs all generated SQL
- `psycopg2-binary` is a pre-packaged version of psycopg2 (no build tools needed); for production, `psycopg` (v3) is the modern alternative
- Connection is managed via context manager (`with` block) for proper cleanup
- SQLAlchemy 2.0+ uses `text()` for raw SQL; the old `engine.execute()` style is deprecated

## Building optimal database models

- **Plan before you model** — a bad schema ruins all other optimisations; get the model right first
- **Common pitfalls of naive models:**
  - *Vulnerability to change* — updating a role's permissions means scanning every user row (slow at scale)
  - *High repetitiveness* — storing `user_role` + `user_role_permissions` on every user duplicates data, wastes disk and memory
  - *Prone to inconsistencies* — a typo like `admin` vs `administrator` creates fragmented data that is hard to clean up
- **Normalise by extracting repeating groups** — move roles/permissions to a separate `roles` table, reference via foreign key
- **Extract disposable data** — `activation_key` is only needed until the user activates; move it to `activation_keys` table and delete the row after activation (avoids updating the main user row)
- **Index high-traffic columns** — `username`, `email`, and `id` are frequently searched; adding `index=True` speeds lookups by 10–100×
- **Don't over-index** — indexing every column wastes disk and slows writes; only index columns used in `WHERE`, `JOIN`, or `ORDER BY`
- **Characteristics of an optimal model:** easy to adapt, maximises host throughput, efficient storage, easy to tune

## Maintaining database consistency

- **Problem:** Multiple parallel queries run simultaneously; some fail due to schema violations, type mismatches, or constraint errors. If one query in a multi-step operation fails, earlier changes must be reverted. A server crash mid-query makes the state unpredictable.
- **Solution: Transactions** — group multiple queries into an atomic unit: either all succeed or all are reverted.

### Utilizing transactions to maintain consistency

- A **transaction** is an atomic unit of database operations where a single failure reverts the entire unit.
- SQLAlchemy implements transactions through **sessions**:
  - `db_session = Session()` — creates a new session (no connection yet).
  - `db_session.add(obj)` — stages objects for insertion.
  - `db_session.commit()` — opens a connection, starts a transaction, runs queries, commits.
  - `db_session.rollback()` — undoes all changes if any query fails.
  - `db_session.close()` — cleans up resources.
- Wrap `commit()` in `try`/`except`; on failure call `rollback()`.
- The `close()` call should go in a `finally` block.


## Understanding lazy loading versus eager loading

- Loading strategy defines **how and when** the ORM retrieves associated data — a major factor in application response time.
- The choice between lazy and eager depends on whether you will access the relationship data.

### Using relationships

- **One-to-One** — one record maps to exactly one related record (e.g., User → ActivationKey).
- **One-to-Many** — one record maps to many related records (e.g., User → Bug reports).
- **Many-to-Many** — records map to multiple records on both sides (e.g., User ↔ Bug assignees).
- With relationships defined via `relationship()`, accessing `user_record.role` automatically uses the relationship — no manual foreign-key lookup needed.

### Lazy loading

- Data is **deferred until accessed** — the relationship holds a query object, not real data.
- When `user_record.role` is called, SQLAlchemy emits a `SELECT` to fetch the related data on demand.
- **Advantage:** Reduces initial response time and memory footprint — ideal when you may not need the relationship.
- **Trade-off:** Extra SQL queries executed later (N+1 problem potential).
- Control: `lazy_load='select'` (default in SQLAlchemy).

### Eager loading

- Data is loaded **immediately** along with the main object in a single query.
- `lazy_load='joined'` — uses a `LEFT OUTER JOIN` to fetch all data in one round trip.
- `lazy_load='subquery'` — emits an extra `SELECT` and joins results in memory.
- **Advantage:** Saves the extra round trips when the relationship will definitely be used.
- **Trade-off:** Larger initial payload and higher memory usage.

### Optimizing data loading

- **Defer data that can be skipped** — use lazy loading when the relationship may not be accessed.
- **Load early if it will be used** — use eager loading when you know the relationship is always needed.
- **Do not load data that is not required** — set `lazy_load='noload'` to skip the relationship entirely (e.g., a simple timestamp update without validation).
- SQLAlchemy provides per-query overrides: `lazyload()`, `joinedload()`, `subqueryload()`, `noload()`.


## Utilizing caching

- **Purpose:** Reduce repeated database round-trips by storing frequently accessed data in a faster-access layer (memory, local disk).
- Caching transforms repeated expensive I/O operations into fast in-memory lookups.
- The right cache strategy depends on data volatility, access patterns, and consistency requirements.

### Caching at the database level

- **Database buffer cache** — PostgreSQL/MySQL cache data pages in memory; repeated reads hit the buffer instead of disk.
- **Materialized views** — pre-computed result sets stored as physical tables; refreshed on a schedule or on demand.
- **Query cache** — the database stores the result of a `SELECT` and returns it for identical queries (deprecated in MySQL 8; rare in PostgreSQL).
- **Replication read replicas** — offload read-heavy traffic to replica databases, keeping the primary free for writes.
- **Index-only scans** — if all needed columns are in the index, the database never touches the table heap; the index itself acts as a cache.

### Caching at the application level (block level)

- **In-memory caches** (Redis, Memcached) — store serialised Python objects or rendered view fragments keyed by a unique identifier (e.g., `user:42:profile`).
- **ORM identity map** — SQLAlchemy's Session ensures that within one session, the same row (same primary key) always returns the same Python object; acts as a write-behind cache.
- **Dog-pile effect** — when a cached item expires and many requests simultaneously hit the backend. Mitigate with lock-based regeneration or stale-while-revalidate patterns.
- **Cache invalidation** — the hardest problem in caching. Strategies:
  - **TTL** — data expires after a fixed time.
  - **Write-through** — update the cache whenever the database is written.
  - **Event-driven** — invalidate cache entries when the underlying data changes (e.g., via database triggers or message queues).

### Using user-level caching

- Cache data that is **user-specific** but **rarely changes** (e.g., user preferences, role permissions, feature flags).
- Example: user's role permissions loaded on login and cached in Redis with a TTL; subsequent requests check the cache before hitting the DB.
- **Cache key pattern:** `{resource}:{user_id}:{identifier}` (e.g., `perm:42:dashboard`).
- **Session caching** — store a serialised user object in the web session itself for very short-lived reads within a single request cycle.
- **Threshold-based** — only cache data that is accessed frequently enough to justify the cache overhead; measure hit rates to validate effectiveness.