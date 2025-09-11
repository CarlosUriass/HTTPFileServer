from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class FolderModel(Base):
    __tablename__ = "folders"

    folder_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    parent_folder_id = Column(Integer, ForeignKey("folders.folder_id"), nullable=True, index=True)
    name = Column(String(255), nullable=False)
    full_path = Column(Text, nullable=False, index=True)  # Ruta completa para búsquedas rápidas
    color = Column(String(20), nullable=False, default="blue")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_modified = Column(DateTime, nullable=True)
    active = Column(Boolean, nullable=False, default=True)
    
    # Relaciones
    parent = relationship("FolderModel", remote_side=[folder_id], back_populates="children")
    children = relationship("FolderModel", back_populates="parent", cascade="all, delete-orphan")
    user = relationship("UserModel", back_populates="folders")
    files = relationship("FileModel", back_populates="folder", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<FolderModel(id={self.folder_id}, name='{self.name}', path='{self.full_path}')>"