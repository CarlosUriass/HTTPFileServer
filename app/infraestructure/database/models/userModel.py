from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class UserModel(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)  # Cambiado de 'id' a 'user_id' para consistencia
    username = Column(String(255), nullable=False, unique=True, index=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    password = Column(String, nullable=False)
    last_login = Column(DateTime, nullable=True)  
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)  
    
    # Relaciones
    folders = relationship("FolderModel", back_populates="user", cascade="all, delete-orphan")
    files = relationship("FileModel", back_populates="user", cascade="all, delete-orphan")  
