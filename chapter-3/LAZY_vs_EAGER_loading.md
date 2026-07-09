# Lazy Loading vs Eager Loading

When a query loads data from a database, the **loading strategy** of the ORM determines how and when associated (related) data is retrieved. Choosing the wrong strategy is a common source of performance problems — both the N+1 problem (too many queries) and massive over-fetching (too much data in one query).

---

## Relationships in SQLAlchemy

Before discussing loading techniques, we need relationships to load.

### Relationship Types

| Type | Example | SQLAlchemy |
|------|---------|-----------|
| **One-to-One** | One User has one ActivationKey | `uselist=False` |
| **One-to-Many** | One User files many Bugs | `relationship()` (default) |
| **Many-to-Many** | Users ↔ Bug assignees | `secondary=` table |

### Defining Relationships

```python
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(25), unique=True)
    role_id = Column(Integer, ForeignKey("roles.id"))

    # This is the relationship — accessed as user.role
    role = relationship("Role")
```

Once the relationship is defined, you can traverse it naturally:

```python
user = session.query(User).first()
role = user.role   # <-- triggers a load
```

Behind the scenes SQLAlchemy uses the relationship to know **which query to run** and **how to join the data**.

---

## Lazy Loading

**Lazy loading** defers the retrieval of related data until the moment the attribute is actually accessed.

### How it works

```python
role = relationship("Role", lazy="select")   # 'select' is the default
```

When you query the parent:

```python
session = Session()
user = session.query(User).first()
# At this point SQLAlchemy has run:
#   SELECT users.id, users.username, users.role_id
#   FROM users LIMIT 1

role = user.role
# Only NOW does it run:
#   SELECT roles.id, roles.name
#   FROM roles
#   WHERE roles.id = <user.role_id>
```

The relationship attribute initially holds a **query object** — not the actual data. The `SELECT` fires only when code dereferences `user.role`.

### Pros

| Benefit | Explanation |
|---------|-------------|
| Fast initial query | Only the parent table is queried |
| Low memory | Related data is not loaded if never accessed |
| On-demand only | No wasted I/O for unused relationships |

### Cons

| Drawback | Explanation |
|----------|-------------|
| N+1 queries | Looping over N parent objects fires N extra queries |
| Unexpected latency | Accessing `user.role` later can surprise with a sudden DB call |
| More round-trips | Each relationship load is a separate network hop |

### The N+1 Problem

```python
users = session.query(User).all()      # 1 query
for user in users:
    print(user.role.name)              # N queries (one per user)
```

Total: **N+1 queries** — the single `SELECT` for users + one `SELECT` per user for the role. For 1 000 users, that is 1 001 queries.

---

## Eager Loading

**Eager loading** retrieves the parent and all specified relationships in a single query (or a known, fixed number of queries).

### Joined Eager Loading (`lazy="joined"`)

```python
role = relationship("Role", lazy="joined")
```

Produces a **LEFT OUTER JOIN**:

```python
user = session.query(User).first()
# SQLAlchemy runs:
#   SELECT users.id, users.username, users.role_id,
#          roles_1.id, roles_1.name
#   FROM users
#   LEFT OUTER JOIN roles AS roles_1 ON roles_1.id = users.role_id
#   LIMIT 1

role = user.role   # Already loaded — no extra query!
```

### Subquery Eager Loading (`lazy="subquery"`)

```python
role = relationship("Role", lazy="subquery")
```

Produces a **second SELECT** that is joined in memory:

```python
user = session.query(User).first()
# 1st query: SELECT ... FROM users LIMIT 1
# 2nd query: SELECT ... FROM roles WHERE roles.id IN (...)
```

### Pros

| Benefit | Explanation |
|---------|-------------|
| Single (or few) queries | Avoids the N+1 trap |
| Predictable latency | All data arrives in one round-trip |
| Works well for always-needed data | No deferred surprises |

### Cons

| Drawback | Explanation |
|----------|-------------|
| Larger payload | Joins bring back duplicated parent data |
| Higher memory | Everything is loaded even if unused |
| Slower initial query | Joins and data transfer take more time |

---

## Per-Query Overrides

Hard-coding the loading strategy in the model definition is inflexible. SQLAlchemy lets you **override** the strategy per-query using special methods:

```python
from sqlalchemy.orm import lazyload, joinedload, subqueryload, noload

# Lazy load this relationship for this query only
users = session.query(User).options(lazyload(User.role)).all()

# Eager load with JOIN
users = session.query(User).options(joinedload(User.role)).all()

# Eager load with subquery
users = session.query(User).options(subqueryload(User.role)).all()

# Skip the relationship entirely
users = session.query(User).options(noload(User.role)).all()
```

This is the most flexible approach — your model definition keeps a sensible default, and each query can choose what is best for that specific use case.

---

## Complete Comparison Example

```python
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from sqlalchemy.orm import lazyload, joinedload

Base = declarative_base()
engine = create_engine("sqlite:///:memory:", echo=True)
Session = sessionmaker(bind=engine)


class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(25), unique=True)
    role_id = Column(Integer, ForeignKey("roles.id"))
    role = relationship("Role")   # default: lazy="select"


Base.metadata.create_all(engine)

# Seed
session = Session()
session.add_all([
    Role(name="admin"),
    Role(name="user"),
    Role(name="moderator"),
])
session.commit()
session.add_all([
    User(username="alice", role_id=1),
    User(username="bob", role_id=2),
    User(username="charlie", role_id=3),
])
session.commit()

# --- LAZY LOADING ---
print("\n=== LAZY ===")
users = session.query(User).all()            # 1 query
for u in users:
    print(u.username, u.role.name)            # 3 additional queries (N+1!)

# --- EAGER LOADING (per-query override) ---
print("\n=== EAGER (joined) ===")
users = session.query(User).options(joinedload(User.role)).all()  # 1 query with JOIN
for u in users:
    print(u.username, u.role.name)            # 0 extra queries

session.close()
```

---

## Decision Guide

| Situation | Strategy | Why |
|-----------|----------|-----|
| You **might not** access the relationship | Lazy (`lazy="select"`) | Avoid loading unused data |
| You **always** access the relationship | Eager (`lazy="joined"`) | Single query, no N+1 |
| You **never** access the relationship | No-load (`lazy="noload"`) | Zero overhead |
| One query needs eager, others don't | Per-query `joinedload()` | Flexible, no model change needed |
| Large result sets with many columns | Lazy or selective eager | Avoid huge JOIN payloads |
| Complex many-to-many chains | Subquery eager | Avoid Cartesian explosion from multiple JOINs |

---

## No-Load Strategy

When you know a relationship will **never** be needed for a particular operation, set `lazy="noload"`:

```python
role = relationship("Role", lazy="noload")
```

This is useful for high-volume writes where you only need the parent's scalar columns:

```python
# Example: update last_active timestamp — no need to load the role
user = session.query(User).first()   # role is NOT loaded at all
user.last_active = datetime.utcnow()
session.commit()
```

---

## Summary

| Strategy | SQL Generated | Data Loaded | Best When |
|----------|---------------|-------------|-----------|
| **Lazy** (`select`) | 1 + N queries | On-demand | Relationship may not be accessed |
| **Joined eager** (`joined`) | 1 query with JOIN | All at once | Relationship is always needed |
| **Subquery eager** (`subquery`) | 2 queries | All at once | Complex joins that would explode with JOIN |
| **No-load** (`noload`) | None for relation | Nothing | Relationship is not needed |

The key is **knowing your data access patterns** — profile your queries, look for N+1 patterns, and choose the strategy that matches how the application actually uses the relationships.
