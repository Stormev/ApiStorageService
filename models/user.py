from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    role = Column(String, nullable=False)  # "seller" "buyer" "warehouse"
    token = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())