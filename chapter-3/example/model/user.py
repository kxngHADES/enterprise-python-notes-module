from database.db_base import Base
from sqlalchemy import Boolean, Date, Integer, String, Column
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    username = Column(String(length=25), nullable=False, unique=True)
    email = Column(String(length=255), unique=True, nullable=False)
    password = Column(String(length=255), nullable=False)
    date_joined = Column(Date, default=datetime.now())
    user_role = Column(String, nullable=False)
    user_role_permissions = Column(Integer, nullable=False)
    account_active = Column(Boolean, default=False)
    activation_key = Column(String(length=32))

    def __repr__(self):
        return f"User: {self.username}"