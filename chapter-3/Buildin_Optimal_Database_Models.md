# Building Optimal Database Models

## 1. Why Model Design Matters First

> *"If a model is not optimal, the rest of the techniques to speed up access to the database will make very little difference."*

Every other optimisation — caching, connection pooling, query tuning — sits on top of the schema. A badly designed schema makes those techniques far less effective. Get the model right first.

---

## 2. The Naive Model — What Not to Do

Let's model a BugZot application user. The requirements:

| Field | Type | Constraints |
|---|---|---|
| First / last name | string | required |
| Username | string (25) | unique, required |
| Email | string (255) | unique, required |
| Password | string (255) | required |
| Date joined | date | auto |
| User role | string | required |
| Role permissions | int | required |
| Account active | bool | default false |
| Activation key | string (32) | optional |

A first attempt might put everything in one table:

```python
from sqlalchemy import String, Integer, Boolean, Date
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String, nullable=False)
    last_name: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[str] = mapped_column(String(25), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    date_joined: Mapped[datetime] = mapped_column(Date, default=datetime.now())
    user_role: Mapped[str] = mapped_column(String, nullable=False)
    user_role_permissions: Mapped[int] = mapped_column(Integer, nullable=False)
    account_active: Mapped[bool] = mapped_column(Boolean, default=False)
    activation_key: Mapped[str | None] = mapped_column(String(32))
```

This runs. It works. But it has three hidden problems that only show up at scale.

---

## 3. Three Problems with the Naive Model

### 3.1 Vulnerability to Change

Suppose management decides: *"All users with `user_role='user'` should now get permission level 5 instead of 3."*

The SQL needed:

```sql
UPDATE users SET user_role_permissions = 5 WHERE user_role = 'user';
```

With a few hundred users this is fine. With **hundreds of thousands** of users:

- The `UPDATE` acquires row-level locks on every matching row
- While it runs, other queries on `users` are blocked or slowed
- If the transaction is large, it can bloat the PostgreSQL WAL (Write-Ahead Log) and trigger autovacuum

If we need to **rename** a role (e.g. `"administrator"` → `"admin"`), we have to scan and update every row that has that role — an expensive migration.

### 3.2 High Repetitiveness

Every user row stores `user_role` (a string like `"admin"`) and `user_role_permissions` (an integer like `7`). For 100 000 users with only 3 distinct roles, we store the same role string ~33 000 times.

- **Disk waste**: Strings take more space than a small integer FK
- **Memory waste**: PostgreSQL's buffer pool fills with duplicated data instead of useful columns
- **Cache inefficiency**: More pages to scan = slower queries

### 3.3 Prone to Inconsistencies

A developer accidentally writes `role = "Admin"` instead of `role = "admin"` in one code path. Now the database has two spellings for the same role. Any query filtering by `user_role = 'admin'` silently misses the `"Admin"` rows.

Fixing this after the fact requires a data-cleansing migration: find all variations, decide which is canonical, and `UPDATE` thousands of rows. This is avoidable with a foreign key constraint.

---

## 4. How to Fix It — Normalisation

The solution is **normalisation**: break the single large table into smaller, related tables where each fact is stored exactly once.

### Step 1: Extract Roles

```python
class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    role_name: Mapped[str] = mapped_column(String(25), nullable=False, unique=True)
    role_permissions: Mapped[int] = mapped_column(Integer, nullable=False)
```

Now a role's name and permissions live in exactly one row. Changing a permission level is a single `UPDATE` on the `roles` table, not a scan of the entire `users` table:

```sql
UPDATE roles SET role_permissions = 5 WHERE role_name = 'user';
```

Renaming is also a single-row change:

```sql
UPDATE roles SET role_name = 'admin' WHERE role_name = 'administrator';
```

### Step 2: Replace the String Column with a Foreign Key

```python
class User(Base):
    __tablename__ = "users"

    # ... other columns ...

    user_role_id: Mapped[int | None] = mapped_column(ForeignKey("roles.id"))
    role: Mapped[Role | None] = relationship(back_populates="users")
```

Now the `users` table stores a small integer FK instead of a string:

```
# Before (naive)
id | username | user_role      | user_role_permissions
1  | alice    | admin          | 7
2  | bob      | user           | 3
3  | carol    | user           | 3
          ↑ string (waste)   ↑ repeated (waste)

# After (normalised)
id | username | user_role_id
1  | alice    | 1
2  | bob      | 2
3  | carol    | 2
          ↑ small integer FK

# roles table
id | role_name | role_permissions
1  | admin     | 7
2  | user      | 3
```

### Step 3: Extract Disposable Data

The `activation_key` is only meaningful until the user activates their account. After that, the column is `NULL` but still takes space in every row (PostgreSQL's fixed-width tuple header, plus the null bitmap).

Better: move it to a separate table. After activation, delete the row. This means:

- The `users` table never stores unused data
- Deleting the key is a cheap `DELETE` on a small table instead of an `UPDATE` on the large `users` table
- No nullable column cluttering the main model

```python
class ActivationKey(Base):
    __tablename__ = "activation_keys"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    activation_key: Mapped[str] = mapped_column(String(32), nullable=False)
```

### Resulting Schema

```
┌─────────────┐       ┌──────────────┐
│    roles    │       │    users     │
│─────────────│       │──────────────│
│ id (PK)     │◄──────│ user_role_id │
│ role_name   │  FK   │ id (PK)      │
│ permissions │       │ first_name   │
└─────────────┘       │ last_name    │
                      │ username     │
┌─────────────────┐   │ email        │
│ activation_keys │   │ password     │
│─────────────────│   │ date_joined  │
│ id (PK)         │   │ account_active│
│ user_id (FK) ───┼──►│              │
│ activation_key  │   └──────────────┘
└─────────────────┘
```

---

## 5. Why This Model Is Optimal

### Easy to adapt

- Changing a role's permissions = 1 `UPDATE` on `roles`
- Renaming a role = 1 `UPDATE` on `roles`
- Adding a new role = 1 `INSERT` on `roles`
- No changes needed in the `users` table or any application code that reads `user.role.role_name`

### Efficient storage

- Role data stored once, not per-user
- Activation key stored separately, deleted after use
- FK columns are small integers, not variable-length strings

### Maximises throughput

- The `users` table is narrower (fewer columns, smaller rows) → more rows fit per page → fewer disk reads per query
- `UPDATE` on `roles` is fast (small table, no row-level locks on `users`)
- Vacuum and autovacuum have less work to do

### Prone to consistency

- The `FOREIGN KEY` constraint on `user_role_id` guarantees the value exists in `roles`
- `role_name` has a `UNIQUE` constraint — no accidental duplicate spellings
- PostgreSQL rejects any attempt to set `user_role_id` to a non-existent role

---

## 6. Indexes — Making Lookups Fast

### What is a database index?

An index is a copy of selected columns stored in a **balanced tree** (B-Tree by default in PostgreSQL) that allows the database to find rows without scanning the entire table.

**Without an index** (sequential scan):

```
users: [row1][row2][row3]...[row100000]
        └── scan every row until username = 'alice'
```

**With an index** (B-Tree lookup):

```
index_username: [alice → row 1][bob → row 2][carol → row 3]...
                      └── O(log n) lookup, typically 3–4 page reads
```

For a table with 1 million rows, a sequential scan reads 1 million rows (slow). A B-Tree index reads ~3–4 index pages + 1 data page (fast). This is often a **100× improvement** or more.

### When to index

| Index | The column is used in... | Example |
|---|---|---|
| Yes | `WHERE` clauses | `WHERE username = 'alice'` |
| Yes | `JOIN` conditions | `JOIN users ON users.id = orders.user_id` |
| Yes | `ORDER BY` | `ORDER BY email` |
| Yes | `UNIQUE` constraints | SQLAlchemy adds an index automatically for `unique=True` |
| No | Low-cardinality columns | `account_active` (only true/false) — unless you filter on it heavily |
| No | Columns never searched | `password_hash` — you look up the user first, then compare the hash |
| No | Tables with < 100 rows | A full scan is faster than traversing the index |

### Adding indexes in SQLAlchemy 2.0

The simplest way: pass `index=True` to `mapped_column`:

```python
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(
        String(25), unique=True, nullable=False, index=True
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
```

This generates:

```sql
CREATE UNIQUE INDEX ix_users_username ON users (username);
CREATE UNIQUE INDEX ix_users_email ON users (email);
```

(The `UNIQUE` constraint already creates an index, so the `index=True` is technically redundant for unique columns — but it's explicit about intent.)

### Composite indexes

For queries that filter by multiple columns, a **composite index** is more efficient than separate single-column indexes:

```python
from sqlalchemy import Index

Index("ix_users_last_first", User.last_name, User.first_name)
```

This generates:

```sql
CREATE INDEX ix_users_last_first ON users (last_name, first_name);
```

This index speeds up:

```sql
SELECT * FROM users WHERE last_name = 'Smith';
SELECT * FROM users WHERE last_name = 'Smith' AND first_name = 'Alice';
```

But it does **not** speed up:

```sql
SELECT * FROM users WHERE first_name = 'Alice';
-- first_name is the second column in the index — the B-Tree can't skip last_name
```

### Partial indexes

A **partial index** only includes rows that match a `WHERE` condition. It is smaller and faster to scan:

```python
Index("ix_users_active", User.account_active, postgresql_where=User.account_active.is_(True))
```

If only 5% of users are active, this index is 95% smaller than a full index on `account_active`.

---

## 7. The Full Workflow — From Python to PostgreSQL Index Lookup

```python
user = session.query(User).filter(User.username == "alice").one()
```

1. SQLAlchemy translates the ORM expression into SQL:

```sql
SELECT users.id, users.first_name, users.last_name, users.username,
       users.email, users.password, users.date_joined,
       users.account_active, users.user_role_id
FROM users
WHERE users.username = 'alice';
```

2. PostgreSQL's query planner checks for a usable index on `username`. It finds `ix_users_username`.

3. PostgreSQL descends the B-Tree: `root → branch → leaf → find 'alice'` — this takes ~3 page reads regardless of table size.

4. The leaf node contains the **ctid** (physical row location `(page_number, tuple_index)`).

5. PostgreSQL fetches the exact data page and returns the row.

6. SQLAlchemy hydrates a `User` Python object from the result set.

7. If you access `user.role`, SQLAlchemy sees that `role` is a lazy `relationship()`. It runs:

```sql
SELECT roles.id, roles.role_name, roles.role_permissions
FROM roles
WHERE roles.id = 1;
```

8. The `roles` table is small (maybe 3 rows), so PostgreSQL does a sequential scan — no index needed.

---

## 8. Common Mistakes to Avoid

| Mistake | Consequence | Fix |
|---|---|---|
| Storing a string column that repeats across rows (e.g. `user_role`) | Wasteful storage, inconsistency risk | Extract to a lookup table + FK |
| Storing derived/calculable data in every row | Redundancy, update anomalies | Compute on read, or store in a summary table |
| Indexing every column | Slows writes (every INSERT/UPDATE/DELETE must update N indexes), wastes disk | Only index what is actually searched |
| Not indexing foreign keys | JOINs between large tables become sequential scans | Always index FKs (SQLAlchemy does NOT auto-index FKs — add `index=True`) |
| Using `VARCHAR(255)` for everything | No semantic constraint, potential waste | Use the actual maximum length |
| Keeping nullable columns that are rarely populated | Wasted space, confusing semantics | Extract to a separate 1:1 table (like `activation_keys`) |

---

## 9. Running the Examples

All scripts are in `code/optimal_models/`. Run them from the `code/` directory:

```bash
cd code

# 1. The naive monolithic model — works now, hurts later
uv run python optimal_models/01_naive_user_model.py

# 2. The refactored models — normalised Role + User + ActivationKey
uv run python optimal_models/02_refactored_models.py

# 3. Indexes — demonstrating single-column, composite, and partial indexes
uv run python optimal_models/03_indexes.py
```

Each script uses `Base.metadata.drop_all(engine)` then `create_all(engine)`, so they start with a clean schema.

---

## 10. Key Takeaways

1. **Design for scale from the start** — normalising early is cheap; migrating later is painful
2. **One fact, one place** — role names and permissions belong in a `roles` table, not duplicated across every user row
3. **Separate disposable data** — short-lived fields like `activation_key` should live in their own table
4. **Index strategically** — index columns used in `WHERE`, `JOIN`, and `ORDER BY`; don't over-index
5. **Foreign keys are free consistency** — they prevent orphaned rows and guarantee referential integrity at the database level, no application code required
6. **The ORM generates the SQL** — always check the logs (`echo=True`) to see what your Python code actually sends to PostgreSQL
