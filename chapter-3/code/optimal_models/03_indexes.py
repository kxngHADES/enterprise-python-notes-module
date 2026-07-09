"""Demonstrates how to add indexes to frequently-queried columns.

Indexes make lookups 10–100× faster but cost write speed and disk space.
Only index columns used in WHERE, JOIN, or ORDER BY clauses."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import datetime

from sqlalchemy import String, Integer, Boolean, Date, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base, engine, Session


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # Don't index role_name — there are very few roles, a full scan is faster
    role_name: Mapped[str] = mapped_column(String(25), nullable=False, unique=True)
    role_permissions: Mapped[int] = mapped_column(Integer, nullable=False)

    users: Mapped[list["User"]] = relationship(back_populates="role")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String, nullable=False)
    last_name: Mapped[str] = mapped_column(String, nullable=False)

    # Good index candidates — searched frequently, high cardinality
    username: Mapped[str] = mapped_column(
        String(25), unique=True, nullable=False, index=True
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )

    password: Mapped[str] = mapped_column(String(255), nullable=False)
    date_joined: Mapped[datetime] = mapped_column(Date, default=datetime.now())
    account_active: Mapped[bool] = mapped_column(Boolean, default=False)
    user_role_id: Mapped[int | None] = mapped_column(ForeignKey("roles.id"))

    role: Mapped[Role | None] = relationship(back_populates="users")


# Composite index: searches filtering by (last_name, first_name)
Index("ix_users_last_first", User.last_name, User.first_name)

# Partial index: only active users (useful when most accounts are inactive)
Index("ix_users_active", User.account_active, postgresql_where=User.account_active.is_(True))


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

with Session() as session:
    # Insert a small sample so we can inspect the generated DDL in logs
    admin_role = Role(role_name="admin", role_permissions=7)
    session.add(admin_role)
    session.flush()

    alice = User(
        first_name="Alice",
        last_name="Smith",
        username="alice",
        email="alice@example.com",
        password="hashed_pw",
        role=admin_role,
    )
    session.add(alice)
    session.commit()

    # Demonstrate an indexed lookup
    user = session.query(User).filter(User.username == "alice").one()
    print(f"Found by indexed column: {user}")

    print("\nIndexes applied:")
    print("  - username (index=True)        --> fast login lookups")
    print("  - email (index=True)           --> fast uniqueness check")
    print("  - ix_users_last_first          --> fast name-based searches")
    print("  - ix_users_active (partial)    --> fast active-user queries")
