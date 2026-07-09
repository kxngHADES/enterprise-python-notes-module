"""Refactored models — normalised Role + User + ActivationKey to avoid the
pitfalls of the naive monolithic User model."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import datetime

from sqlalchemy import String, Integer, Boolean, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base, engine, Session


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    role_name: Mapped[str] = mapped_column(String(25), nullable=False, unique=True)
    role_permissions: Mapped[int] = mapped_column(Integer, nullable=False)

    users: Mapped[list["User"]] = relationship(back_populates="role")

    def __repr__(self) -> str:
        return f"<Role {self.role_name}>"


class ActivationKey(Base):
    __tablename__ = "activation_keys"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    activation_key: Mapped[str] = mapped_column(String(32), nullable=False)

    def __repr__(self) -> str:
        return f"<ActivationKey for user {self.user_id}>"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String, nullable=False)
    last_name: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[str] = mapped_column(String(25), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    date_joined: Mapped[datetime] = mapped_column(Date, default=datetime.now())
    account_active: Mapped[bool] = mapped_column(Boolean, default=False)

    # FK → Role instead of storing role name + permissions on every row
    user_role_id: Mapped[int | None] = mapped_column(ForeignKey("roles.id"))
    role: Mapped[Role | None] = relationship(back_populates="users")

    # Activation key lives in its own table — delete it after activation
    activation_keys: Mapped[list[ActivationKey]] = relationship()

    def __repr__(self) -> str:
        return f"<User {self.username}>"


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

with Session() as session:
    admin_role = Role(role_name="admin", role_permissions=7)
    user_role = Role(role_name="user", role_permissions=3)
    session.add_all([admin_role, user_role])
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
    session.flush()

    key = ActivationKey(user_id=alice.id, activation_key="abc123def456")
    session.add(key)
    session.commit()

    print(f"Created {alice} with role={alice.role}")
    print("Role name and permissions live in the 'roles' table — shared by all users.")
    print("Activation key is in its own table — delete the row after activation.")
