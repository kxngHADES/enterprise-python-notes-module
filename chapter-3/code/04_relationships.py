"""One-to-many and many-to-many relationships with PostgreSQL."""

from datetime import date

from sqlalchemy import (
    String, Float, Integer, ForeignKey, Table, Column,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base, engine, Session


# ---------- one-to-many ----------

class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    orders: Mapped[list["Order"]] = relationship(back_populates="customer")

    def __repr__(self) -> str:
        return f"Customer(id={self.id}, name={self.name!r})"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_date: Mapped[date]
    total: Mapped[float] = mapped_column(Float)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    customer: Mapped[Customer] = relationship(back_populates="orders")

    def __repr__(self) -> str:
        return f"Order(id={self.id}, date={self.order_date}, total={self.total})"


# ---------- many-to-many ----------

order_product = Table(
    "order_product",
    Base.metadata,
    Column("order_id", ForeignKey("orders.id"), primary_key=True),
    Column("product_id", ForeignKey("products.id"), primary_key=True),
)


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[float] = mapped_column(Float)
    stock: Mapped[int] = mapped_column(default=0)
    orders: Mapped[list[Order]] = relationship(secondary=order_product, back_populates="products")

    def __repr__(self) -> str:
        return f"Product(id={self.id}, name={self.name!r}, price={self.price}, stock={self.stock})"


Order.products = relationship("Product", secondary=order_product, back_populates="orders")


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)


if __name__ == "__main__":
    with Session() as session:
        # one-to-many: customer -> orders
        alice = Customer(name="Alice")
        order1 = Order(order_date=date(2025, 3, 1), total=150.00)
        order2 = Order(order_date=date(2025, 3, 15), total=89.50)
        alice.orders.extend([order1, order2])
        session.add(alice)
        session.flush()

        # many-to-many: orders <-> products
        laptop = Product(name="Laptop", price=999.99)
        mouse = Product(name="Mouse", price=19.99)
        keyboard = Product(name="Keyboard", price=49.99)
        session.add_all([laptop, mouse, keyboard])
        session.flush()

        order1.products.extend([laptop, mouse])
        order2.products.append(keyboard)
        session.commit()

    with Session() as session:
        customers = session.query(Customer).all()
        for c in customers:
            print(f"\n{c.name}")
            for o in c.orders:
                print(f"  {o}")
                for p in o.products:
                    print(f"    - {p}")
