"""Setting up SQLAlchemy engine and testing the connection with PostgreSQL."""

from sqlalchemy import text
from database import engine

print(f"Database URL: {engine.url!r}")

with engine.connect() as conn:
    result = conn.execute(text("SELECT version();"))
    print(f"PostgreSQL version: {result.scalar()}")
