"""Create, Read, Update, Delete operations with PostgreSQL."""

from sqlalchemy import String, Float, select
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


def create_examples():
    with Session() as session:
        product1 = Product(name="Laptop", price=999.99, stock=10)
        product2 = Product(name="Mouse", price=19.99, stock=50)
        product3 = Product(name="Keyboard", price=49.99, stock=25)

        session.add_all([product1, product2, product3])
        session.commit()
        print(f"Created: {product1}")
        print(f"Created: {product2}")
        print(f"Created: {product3}")


def read_examples():
    with Session() as session:
        all_products = session.execute(select(Product)).scalars().all()
        print("\n--- All products ---")
        for p in all_products:
            print(f"  {p}")

        cheap = session.execute(
            select(Product).where(Product.price < 50)
        ).scalars().all()
        print(f"\n--- Products under $50 ---")
        for p in cheap:
            print(f"  {p}")


def update_example():
    with Session() as session:
        product = session.execute(
            select(Product).where(Product.name == "Mouse")
        ).scalar_one()
        print(f"\nBefore update: {product}")
        product.price = 14.99
        product.stock = 100
        session.commit()
        session.refresh(product)
        print(f"After update:  {product}")


def delete_example():
    with Session() as session:
        product = session.execute(
            select(Product).where(Product.name == "Keyboard")
        ).scalar_one()
        print(f"\nDeleting: {product}")
        session.delete(product)
        session.commit()

    with Session() as session:
        remaining = session.execute(select(Product)).scalars().all()
        print(f"\n--- Remaining products after delete ---")
        for p in remaining:
            print(f"  {p}")


if __name__ == "__main__":
    create_examples()
    read_examples()
    update_example()
    delete_example()
