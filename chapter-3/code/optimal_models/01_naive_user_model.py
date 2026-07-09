"""Naive User model — demonstrates common design mistakes that hurt at scale."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import datetime

from sqlalchemy import String, Integer, Boolean, Date
from sqlalchemy.orm import Mapped, mapped_column

from database import Base, engine, Session


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String, nullable=False)
    last_name: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[str] = mapped_column(String(25), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    date_joined: Mapped[datetime] = mapped_column(Date, default=datetime.now())
    user_role: Mapped[str] = mapped_column(String, nullable=False)          # ← "admin", "user", "moderator" — repeated text
    user_role_permissions: Mapped[int] = mapped_column(Integer, nullable=False)  # ← bitmap stored per user — wasteful
    account_active: Mapped[bool] = mapped_column(Boolean, default=False)
    activation_key: Mapped[str | None] = mapped_column(String(32))          # ← unused after activation, clutters the row

    def __repr__(self) -> str:
        return f"<User {self.username}>"


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

with Session() as session:
    alice = User(
        first_name="Alice",
        last_name="Smith",
        username="alice",
        email="alice@example.com",
        password="hashed_pw",
        user_role="admin",
        user_role_permissions=7,
        activation_key="abc123def456",
    )
    session.add(alice)
    session.commit()
    print(f"Created {alice}")
    print("Table 'users' created with all columns in one monolithic model")
