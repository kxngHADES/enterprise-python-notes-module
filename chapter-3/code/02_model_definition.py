"""Defining ORM models using SQLAlchemy 2.0 declarative style with PostgreSQL."""

from sqlalchemy import String, Float
from sqlalchemy.orm import Mapped, mapped_column

from database import Base, engine, Session


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[float] = mapped_column(Float)
    stock: Mapped[int]

    def __repr__(self) -> str:
        return f"Product(id={self.id}, name={self.name!r}, price={self.price}, stock={self.stock})"


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

with Session() as session:
    existing = session.query(Product).count()
    print(f"Products table ready — currently {existing} row(s)")
