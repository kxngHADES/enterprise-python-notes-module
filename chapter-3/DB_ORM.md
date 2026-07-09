# Database & ORM with SQLAlchemy 2.0 + PostgreSQL

## 1. What Is an ORM and Why Use One?

**ORM** stands for **Object Relational Mapper**. It maps database tables to Python classes and rows to Python objects:

| Database concept | ORM concept |
|---|---|
| Table (`products`) | Python class (`Product`) |
| Row (one record) | Instance (`Product(name="Laptop", price=999.99)`) |
| Column (`price`) | Attribute (`product.price`) |
| Foreign key / JOIN | Python attribute access (`order.customer.name`) |

### Benefits

- **Abstraction from vendor SQL** — switch from PostgreSQL to SQLite to MySQL by changing one line (the connection URI). The ORM handles dialect differences.
- **No repetitive SQL** — write model definitions once; every query is a method call, not a handwritten string. Fewer typos, fewer injection holes.
- **Maintainability** — add a column in one place (the model class); every query in the app picks it up automatically.
- **Productivity** — think in objects and relationships, not in `JOIN ... ON ... WHERE ...`.

---

## 2. How SQLAlchemy Talks to PostgreSQL (The Networking Layer)

```
┌─────────────────────────────────────────────┐
│           Your Python Code                  │
│  Product(name="Laptop", price=999.99)       │
│  session.add(product)                       │
│  session.commit()                           │
└──────────────────┬──────────────────────────┘
                   │
          ┌────────▼────────┐
          │   SQLAlchemy    │  (ORM — translates method calls to SQL)
          │  (SQL toolkit)  │
          └────────┬────────┘
                   │ "INSERT INTO products ..."
          ┌────────▼────────┐
          │    psycopg2     │  (DBAPI driver — speaks PostgreSQL wire protocol)
          │ (Python ↔ PG)   │
          └────────┬────────┘
                   │ TCP/IP (port 5432)
          ┌────────▼────────┐
          │   PostgreSQL    │  (server process)
          │    (database)   │
          └─────────────────┘
```

### The connection URI

```
postgresql+psycopg2://postgres:mypass@localhost:5432/BugZot
│                          │       │       │      │    └── database name
│                          │       │       │      └── post (default: 5432)
│                          │       │       └── host (localhost or IP) 
│                          │       └── password 
│                          └── username
│          
└── dialect + driver
```

- **dialect** = `postgresql` — tells SQLAlchemy what SQL syntax to generate
- **driver** = `psycopg2` — the Python library that actually opens the TCP socket and sends bytes to PostgreSQL using PostgreSQL's wire protocol
- SQLAlchemy never connects directly; it delegates to `psycopg2`, which handles the network handshake, authentication, and binary data transfer

---

### Dependencies (`pyproject.toml`)

```toml
[project]
name = "code"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "sqlalchemy>=2.0",      # the ORM toolkit
    "psycopg2-binary>=2.9", # PostgreSQL driver (pre-compiled, no build tools needed)
    "python-dotenv>=1.2",   # read .env files
]
```

Install with `uv` (or `pip`):

```bash
uv sync
# or: pip install sqlalchemy psycopg2-binary python-dotenv
```

### The `.env` file (why we separate config from code)

```env
# PostgreSQL connection settings
DB_HOST=localhost
DB_PORT=5432
DB_NAME=BugZot
DB_USER=postgres
DB_PASSWORD=
```

- **Never hardcode credentials** — the `.env` file is listed in `.gitignore` so secrets stay local
- Each developer/environment has its own `.env`; the code stays portable
- `python-dotenv` loads these into `os.getenv()` at runtime

---

## 3. The Engine & Session — How the Pipeline Works

### `database.py` — shared infrastructure

```python
from dotenv import load_dotenv
from os import getenv

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()                                   # reads .env into process env

DB_USER = getenv("DB_USER", "postgres")
DB_PASSWORD = getenv("DB_PASSWORD", "")
DB_HOST = getenv("DB_HOST", "localhost")
DB_PORT = getenv("DB_PORT", "5432")
DB_NAME = getenv("DB_NAME", "postgres")

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL, echo=True)  # ← the connection pool
Session = sessionmaker(bind=engine)              # ← a Session factory


class Base(DeclarativeBase):                     # ← root for all models
    pass
```

### `create_engine()` — what it actually does

1. Parses the URI → extracts dialect (`postgresql`), driver (`psycopg2`), host, port, user, password, database
2. Imports `psycopg2` under the hood
3. Creates a **connection pool** (default: `QueuePool`, max 5 connections)
   - It does **not** open a connection yet — the pool is lazy
   - The first `engine.connect()` or query actually opens the TCP socket to PostgreSQL
4. `echo=True` logs every SQL statement to stdout — critical for learning what the ORM generates

### `sessionmaker()` — the session factory

```python
Session = sessionmaker(bind=engine)
```

- `Session` is a class (not an instance). Calling `Session()` gives you a new `Session` object
- Each `Session` is a **workspace** — it holds onto objects you've loaded, tracks changes, and flushes them to the database when you commit

### Why always use the context manager?

```python
with Session() as session:
    session.add(product)
    session.commit()
```

- The `with` block calls `session.close()` automatically when done
- Close releases the underlying DBAPI connection back to the pool (not to PostgreSQL — the TCP connection stays alive for reuse)
- Without `.close()`, connections can leak and exhaust the pool

---

## 5. Defining Models (The Declarative Pattern)

### Model = what the ORM sees vs what PostgreSQL sees

```python
from sqlalchemy import String, Float
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class Product(Base):
    __tablename__ = "products"                         # ← table name in PG

    id: Mapped[int] = mapped_column(primary_key=True)  # SERIAL PRIMARY KEY
    name: Mapped[str] = mapped_column(String(100))     # VARCHAR(100) NOT NULL
    price: Mapped[float] = mapped_column(Float)         # FLOAT NOT NULL
    stock: Mapped[int]                                  # INTEGER NOT NULL

    def __repr__(self) -> str:
        return f"Product(id={self.id}, name={self.name!r}, price={self.price}, stock={self.stock})"
```

### Mapping breakdown

| Python | Generated SQL |
|---|---|
| `id: Mapped[int] = mapped_column(primary_key=True)` | `id SERIAL NOT NULL PRIMARY KEY` |
| `name: Mapped[str] = mapped_column(String(100))` | `name VARCHAR(100) NOT NULL` |
| `price: Mapped[float] = mapped_column(Float)` | `price FLOAT NOT NULL` |
| `stock: Mapped[int]` | `stock INTEGER NOT NULL` |

- `Mapped[type]` tells the type checker (mypy, pyright) the attribute's type
- `mapped_column()` configures the database column — type, constraints, defaults, etc.
- If you omit `mapped_column(...)`, SQLAlchemy infers column type from the `Mapped[]` annotation

### Creating the table in PostgreSQL

```python
Base.metadata.create_all(engine)  # ← generates and executes CREATE TABLE
```

Under the hood, this runs:

```sql
CREATE TABLE products (
    id SERIAL NOT NULL,
    name VARCHAR(100) NOT NULL,
    price FLOAT NOT NULL,
    stock INTEGER NOT NULL,
    PRIMARY KEY (id)
)
```

- `SERIAL` is PostgreSQL's auto-incrementing integer (creates an implicit sequence)
- `Base.metadata` collects all model classes that inherit from `Base` — you only need one `create_all()` call for all tables

---

## 6. CRUD Operations — What the ORM Does for You

### Create — Python objects become INSERT statements

```python
product = Product(name="Laptop", price=999.99, stock=10)
session.add(product)
session.commit()
```

**What SQLAlchemy does:**

1. The `Session` puts `product` into its **identity map** (a dict of `{table_name, primary_key: object}`)
2. `session.commit()` triggers a **flush** — the ORM scans all tracked objects for unsaved changes
3. Generates and executes:

```sql
INSERT INTO products (name, price, stock) VALUES ('Laptop', 999.99, 10) RETURNING id
```

4. `RETURNING id` fetches the auto-generated primary key back from PostgreSQL and sets `product.id`
5. `commit()` sends a `COMMIT` to PostgreSQL — the transaction is now durable

**Why `session.add_all()`?** — batch multiple inserts in one round trip:

```python
session.add_all([product1, product2, product3])
session.commit()
```

SQLAlchemy uses `INSERT ... VALUES (...), (...), (...)` (multi-row insert) to reduce network latency.

### Read — Python expressions become SELECT statements

```python
from sqlalchemy import select

# All products
result = session.execute(select(Product))
all_products = result.scalars().all()

# Filtered
cheap = session.execute(
    select(Product).where(Product.price < 50)
).scalars().all()

# Single row
mouse = session.execute(
    select(Product).where(Product.name == "Mouse")
).scalar_one()
```

**Generated SQL:**

```sql
SELECT products.id, products.name, products.price, products.stock
FROM products
WHERE products.price < 50
```

**Why `.scalars()`?**
- `session.execute()` returns a `Result` object with rows as tuples `(Product.id, Product.name, ...)`
- `.scalars()` unwraps single-entity results so you get `Product` objects directly
- `.all()` fetches all matching rows; `.scalar_one()` expects exactly one row (raises error if 0 or >1)

### Update — modify the Python object, commit

```python
mouse = session.execute(
    select(Product).where(Product.name == "Mouse")
).scalar_one()

mouse.price = 14.99    # ← just change the attribute
mouse.stock = 100
session.commit()       # ← ORM detects the change
```

**How the ORM knows what changed:**

1. When you load an object via a query, the `Session` takes a **snapshot** of its attributes
2. On `commit()`, it compares current values to the snapshot
3. Only changed columns appear in the `UPDATE` statement:

```sql
UPDATE products SET price=14.99, stock=100 WHERE products.id = 2
```

This is the **Unit of Work** pattern — the ORM batches all changes and sends minimal SQL.

`session.refresh(product)` re-reads the row from PostgreSQL (useful if a trigger or default changed a column server-side).

### Delete

```python
product = session.execute(
    select(Product).where(Product.name == "Keyboard")
).scalar_one()
session.delete(product)
session.commit()
```

```sql
DELETE FROM products WHERE products.id = 3
```

After deletion, the `Session` removes the object from the identity map. The Python object still exists but is **detached** — trying to access its attributes may raise `DetachedInstanceError`.

---

## 7. Relationships — How Tables Connect

### One-to-Many: Customer → Orders

A customer has many orders; an order belongs to one customer.

```python
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    orders: Mapped[list["Order"]] = relationship(back_populates="customer")
    #             ↑ tells ORM: Customer.orders is a list of Order objects


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_date: Mapped[date]
    total: Mapped[float] = mapped_column(Float)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    #                                     ↑ actual FK constraint in the DB
    customer: Mapped[Customer] = relationship(back_populates="orders")
```

**Generated SQL:**

```sql
CREATE TABLE customers (
    id SERIAL NOT NULL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE orders (
    id SERIAL NOT NULL PRIMARY KEY,
    order_date DATE NOT NULL,
    total FLOAT NOT NULL,
    customer_id INTEGER NOT NULL,
    FOREIGN KEY(customer_id) REFERENCES customers (id)
);
```

**How `relationship()` works:**
- `Customer.orders` — purely Python; no column in the DB. It tells SQLAlchemy: "when I access `customer.orders`, run `SELECT * FROM orders WHERE customer_id = ?`"
- `Order.customer` — also purely Python; no column beyond `customer_id`. It tells SQLAlchemy: "when I access `order.customer`, run `SELECT * FROM customers WHERE id = ?`"
- `back_populates="..."` links the two sides so setting one updates the other in-memory without an extra query

**Using the relationship:**

```python
alice = Customer(name="Alice")
order1 = Order(order_date=date(2025, 3, 1), total=150.00)
alice.orders.extend([order1, order2])  # ← sets order.customer_id = alice.id
session.add(alice)                     # ← cascades: orders are saved too
session.commit()
```

SQLAlchemy knows that appending to `alice.orders` should set `order1.customer_id = alice.id`. When `alice` is inserted and gets its auto-generated `id`, the ORM re-fires the INSERT for the orders with the correct foreign key (this is why we call `flush()` before using the FK value).

### Many-to-Many: Orders ↔ Products

An order can have many products; a product can appear in many orders.

This needs an **association table**:

```python
from sqlalchemy import Table, Column

order_product = Table(
    "order_product",
    Base.metadata,
    Column("order_id", ForeignKey("orders.id"), primary_key=True),
    Column("product_id", ForeignKey("products.id"), primary_key=True),
)


class Product(Base):
    __tablename__ = "products"
    # ... id, name, price, stock ...
    orders: Mapped[list["Order"]] = relationship(
        secondary=order_product,        # ← the association table
        back_populates="products",
    )


class Order(Base):
    # ... id, order_date, total, customer_id ...
    products: Mapped[list["Product"]] = relationship(
        secondary=order_product,
        back_populates="orders",
    )
```

**Generated SQL for the association table:**

```sql
CREATE TABLE order_product (
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    PRIMARY KEY (order_id, product_id),
    FOREIGN KEY(order_id) REFERENCES orders (id),
    FOREIGN KEY(product_id) REFERENCES products (id)
);
```

- The composite primary key `(order_id, product_id)` also prevents duplicates automatically
- No model class is needed for `order_product` — SQLAlchemy manages it transparently

**Using the many-to-many:**

```python
order1.products.extend([laptop, mouse])
order2.products.append(keyboard)
session.commit()
```

SQLAlchemy detects the new entries in the `order_product` table and runs:

```sql
INSERT INTO order_product (order_id, product_id) VALUES (1, 1), (1, 2);
INSERT INTO order_product (order_id, product_id) VALUES (2, 3);
```

### Lazy Loading vs Eager Loading

```python
for c in customers:        # 1 query: SELECT * FROM customers
    for o in c.orders:     # N queries: SELECT * FROM orders WHERE customer_id = ?
        print(o)
```

By default, `relationship()` uses **lazy loading** — related objects are fetched on demand. This causes the **N+1 problem** (one query for customers, then one per customer for orders).

You can switch to eager loading:

```python
orders: Mapped[list["Order"]] = relationship(back_populates="customer", lazy="joined")
# or at query time:
from sqlalchemy.orm import joinedload
customers = session.query(Customer).options(joinedload(Customer.orders)).all()
```

This generates a `LEFT OUTER JOIN` so all data comes back in one query.

---

## 8. The Complete Lifecycle of a SQLAlchemy Operation

When you run:

```python
session.add(Product(name="Laptop", price=999.99, stock=10))
session.commit()
```

Here is exactly what happens step-by-step:

```
1. session.add(product)
   └─ puts product into Session's "pending" list
   └─ no SQL yet

2. session.commit()
   ├─ 2a. flush
   │   ├─ assigns an INSERT statement to the pending object
   │   ├─ calls psycopg2.execute("INSERT INTO products ... RETURNING id")
   │   ├─ psycopg2 opens a TCP connection to localhost:5432 (if pool is empty)
   │   ├─ PostgreSQL authenticates, executes INSERT, returns the new id
   │   ├─ SQLAlchemy sets product.id = <returned value>
   │   └─ moves product from "pending" to "persistent"
   │
   └─ 2b. commit transaction
       ├─ psycopg2 sends COMMIT to PostgreSQL
       ├─ PostgreSQL writes WAL (Write-Ahead Log) to disk
       └─ transaction is now durable
```

---

## 9. Running the Examples

All scripts are in the `code/` directory. Run each with `uv run` from that directory:

```bash
cd code

# 1. Verify the PostgreSQL connection
uv run python 01_setup_connection.py
# Output: PostgreSQL version: PostgreSQL 18.4 on ...

# 2. Define the Product model and create the table
uv run python 02_model_definition.py
# Output: Products table ready — currently 0 row(s)

# 3. Full CRUD cycle
uv run python 03_crud_operations.py
# Output: Created: Product(id=1, name='Laptop', ...)
#         --- All products ---
#         --- Products under $50 ---
#         Before/After update
#         --- Remaining products after delete ---

# 4. One-to-many and many-to-many relationships
uv run python 04_relationships.py
# Output: Alice
#           Order(id=1, ...)
#             - Product(id=1, ...)
#             - Product(id=2, ...)
#           ...
```

Each script calls `Base.metadata.drop_all(engine)` first, so they are safe to re-run.

---

## 10. Key Takeaways

| Concept | Why it matters |
|---|---|
| **Engine** = connection pool | Reuses TCP connections to PostgreSQL; don't create one per request |
| **Session** = workspace | Tracks object changes; always use `with Session():` to auto-close |
| **Model** = table definition | Single source of truth for the schema |
| **`session.commit()`** = flush + COMMIT | Flush sends SQL, COMMIT makes it durable; you need both |
| **`relationship()`** = virtual column | No database column; tells the ORM how to JOIN automatically |
| **Lazy loading** (default) | Convenient but watch for N+1 queries on large datasets |
| **`echo=True`** | Shows you exactly what SQL the ORM generates — invaluable for debugging and learning |

---

## 11. Common Pitfalls

| Mistake | What happens | Fix |
|---|---|---|
| Forgetting `session.commit()` | Data never reaches PostgreSQL | Always `.commit()` after `add()`/`delete()` |
| Using same `Base` for two different engine URLs | Tables created in wrong database | Use separate `Base` subclasses for separate DBs |
| Modifying an object outside a session | `DetachedInstanceError` | Load, modify, and commit within the same session scope |
| Not calling `.scalars()` | Getting tuples instead of model objects | `.scalars()` unwraps single-entity results |
| Hardcoding passwords in code | Security leak | Use `.env` + `python-dotenv` (already set up here) |

---

## 12. Further Reading

- [SQLAlchemy 2.0 documentation](https://docs.sqlalchemy.org/)
- [psycopg2 documentation](https://www.psycopg.org/docs/)
- [PostgreSQL wire protocol](https://www.postgresql.org/docs/current/protocol.html) — what psycopg2 speaks under the hood
