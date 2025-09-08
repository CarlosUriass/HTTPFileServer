from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.core.database import Base

class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, index=True)
    password = Column(String, nullable=False)
    last_login = Column(DateTime, nullable=True)  
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)  
