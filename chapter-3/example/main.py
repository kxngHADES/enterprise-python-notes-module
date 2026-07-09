from database.db_base import Base, engine, SessionLocal, get_db
from model.user import User


def create_tables():
    """Create all database tables defined by models that inherit from Base."""
    print("Creating database tables ...")
    Base.metadata.create_all(bind=engine)
    print("Done.")


def main():
    create_tables()
    print("Setup complete.")


if __name__ == "__main__":
    main()
