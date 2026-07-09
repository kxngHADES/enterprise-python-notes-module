# Maintaining Database Consistency

In an enterprise application, many database operations run in parallel — user requests, maintenance jobs, batch imports. Not all queries succeed. Failures happen due to schema violations, wrong data types, constraint breaches, or even server crashes. If a failure is part of a larger multi-step operation, the changes made by the steps that already ran must be undone, or the database ends up in an inconsistent state.

The solution is **transactions**.

---

## What is a Transaction?

A transaction groups multiple database queries into a single **atomic unit**:

- **All queries succeed** → the changes are committed permanently.
- **Any query fails** → all changes are reverted (rolled back) as if nothing happened.
- **Server crashes mid-transaction** → the database automatically discards the incomplete transaction on recovery.

This behaviour is known as **ACID** (Atomicity, Consistency, Isolation, Durability).

---

## Transactions in SQLAlchemy

SQLAlchemy provides transaction support through its **Session** abstraction.

### Basic Flow

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Role, User, ActivationKey

# 1. Create the database engine
db_engine = create_engine("postgresql://bugzot:alphonso@localhost/bugzot")

# 2. Create a session factory
Session = sessionmaker(bind=db_engine)


def load_data(db_record):
    # 3. Parse the record into model objects
    role = get_role(db_record)
    user = get_user(db_record)
    activation_key = get_activation_key(db_record)

    # 4. Open a new session
    db_session = Session()

    # 5. Stage the objects
    db_session.add(role)
    db_session.add(user)
    db_session.add(activation_key)

    try:
        # 6. Commit — runs the transaction
        db_session.commit()
    except:
        # 7. Revert everything on failure
        db_session.rollback()
        raise
    finally:
        # 8. Clean up
        db_session.close()
```

### Step-by-step Breakdown

| Step | Code | What happens |
|------|------|-------------|
| Engine | `create_engine(uri)` | Represents the database connection pool. No actual connection is opened yet. |
| Session factory | `sessionmaker(bind=engine)` | A callable factory that produces new `Session` objects. |
| New session | `db_session = Session()` | Creates a session. **No connection yet** — the session is lazy. |
| Add objects | `db_session.add(obj)` | Stages the object for insertion (the object is now *pending*). |
| Commit | `db_session.commit()` | Opens a connection, starts a transaction, flushes all staged SQL, and commits. |
| Rollback | `db_session.rollback()` | Reverts any changes made during the current transaction. |
| Close | `db_session.close()` | Releases the connection back to the pool and frees resources. |

### Important: Sessions are Lazy

When `Session()` is called, **no database connection is established** and **no transaction is started**. The connection and transaction only begin when:

- `commit()` is called
- `query()` is called
- `execute()` is called
- `flush()` is explicitly called

```python
db_session = Session()          # No connection
db_session.add(user)            # Still no connection (pending)
db_session.commit()             # NOW: connect + begin + execute + commit + end
```

---

## Real-World Example: CSV Data Migration

Imagine migrating user records from a legacy CSV dump into a new database. Each row in the CSV must create three related records: a `Role`, a `User`, and an `ActivationKey`. If creating any one of them fails, none of the three should be persisted.

### Models

```python
# models.py
from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    permissions = Column(Integer, nullable=False, default=0)

    def __repr__(self):
        return f"<Role {self.name}>"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(25), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    date_joined = Column(Date, nullable=False)
    account_active = Column(Boolean, default=False)

    role = relationship("Role")

    def __repr__(self):
        return f"<User {self.username}>"


class ActivationKey(Base):
    __tablename__ = "activation_keys"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    key = Column(String(32), unique=True, nullable=False)
    created_at = Column(Date, nullable=False)
    used = Column(Boolean, default=False)

    def __repr__(self):
        return f"<ActivationKey {self.key}>"
```

### Migration Script

```python
# migrate.py
import csv
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Role, User, ActivationKey

DATABASE_URL = "postgresql://bugzot:alphonso@localhost/bugzot"
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)


def parse_row(row):
    """Convert a CSV row dict into a (role, user, activation_key) tuple."""
    role = Role(name=row["role"], permissions=int(row["permissions"]))
    user = User(
        username=row["username"],
        email=row["email"],
        password=row["password"],
        role_id=None,  # will be set after role is flushed
        date_joined=date.fromisoformat(row["date_joined"]) if row["date_joined"] else date.today(),
        account_active=row["account_active"].lower() == "true",
    )
    activation_key = ActivationKey(
        key=row["activation_key"],
        created_at=date.today(),
        used=False,
    )
    return role, user, activation_key


def load_row(row):
    """Load one CSV row into the database within a single transaction."""
    role, user, activation_key = parse_row(row)

    session = Session()
    try:
        session.add(role)
        session.flush()          # sends INSERT so role.id is populated

        user.role_id = role.id
        session.add(user)
        session.flush()          # sends INSERT so user.id is populated

        activation_key.user_id = user.id
        session.add(activation_key)

        session.commit()
        print(f"  + {user.username} loaded OK")
    except Exception as exc:
        session.rollback()
        print(f"  ! {user.username or row['username']} FAILED: {exc}")
        raise
    finally:
        session.close()


def main():
    # Create all tables
    Base.metadata.create_all(engine)
    print("Tables created.")

    # Read CSV and import row by row
    with open("users.csv", newline="") as f:
        reader = csv.DictReader(f)
        total = 0
        for row in reader:
            load_row(row)
            total += 1

    print(f"Imported {total} rows.")


if __name__ == "__main__":
    main()
```

### What the Transaction Protects

Consider this scenario:

1. `session.add(role)` — succeeds.
2. `session.add(user)` — succeeds.
3. `session.add(activation_key)` — **fails** (e.g., duplicate key violation).

Because all three `add()` calls belong to the same session, and `commit()` is the single atomic action:

- The `role` and `user` that were already flushed are **rolled back**.
- The database never sees an orphaned user without an activation key.
- After `rollback()`, the database is in exactly the same state as before `load_row()` was called.

---

## SQLAlchemy Session Lifecycle

```
Session()
    │
    ├── add(obj)          → obj is now PENDING (not yet in DB)
    ├── flush()           → obj becomes PERSISTENT (INSERT sent, not committed)
    ├── commit()          → all changes COMMITTED (transaction ends)
    ├── rollback()        → all changes DISCARDED (transaction ends)
    └── close()           → session is DETACHED from all objects
```

- **PENDING**: Added to session but not yet flushed to DB.
- **PERSISTENT**: Flushed to DB but not yet committed (visible only inside the current transaction).
- **DETACHED**: Session closed; objects can still be used but are not tracked.

---

## Context Manager Alternative

Instead of `try/except/finally`, you can use a context manager:

```python
def load_row(row):
    role, user, activation_key = parse_row(row)
    session = Session()
    with session.begin():       # auto-commits or auto-rollbacks
        session.add(role)
        session.flush()
        user.role_id = role.id
        session.add(user)
        session.flush()
        activation_key.user_id = user.id
        session.add(activation_key)
```

`session.begin()` handles the transaction lifecycle: if the block exits normally it commits; if an exception is raised it rolls back.

---

## Transaction Best Practices

| Do | Don't |
|----|-------|
| Keep transactions **short** — open, work, commit, close | Hold a transaction open across user input or network calls |
| Use `try/except/rollback` or `session.begin()` | Catch and swallow exceptions without rollback |
| Call `close()` in a `finally` block | Let sessions accumulate (connection leak) |
| Flush early to detect errors before commit | Assume all `add()` calls will succeed at commit time |
| Use separate sessions for independent operations | Share a single session across threads |

---

## Summary

| Concept | Detail |
|---------|--------|
| **Transaction** | Atomic unit of work — all changes or none |
| **ACID** | Atomicity, Consistency, Isolation, Durability |
| **SQLAlchemy** | Sessions manage transactions automatically |
| **Commit** | Permanently writes changes |
| **Rollback** | Reverts all changes in the transaction |
| **Lazy connection** | Session opens a DB connection only when needed (commit/query) |
| **Context manager** | `session.begin()` for automatic commit/rollback |
