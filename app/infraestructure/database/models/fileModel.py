from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, BigInteger, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class FileModel(Base):
    __tablename__ = "files"

    file_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    folder_id = Column(Integer, ForeignKey("folders.folder_id"), nullable=True, index=True)  # NULL si está en la raíz
    name = Column(String(255), nullable=False)
    original_name = Column(String(255), nullable=False)  # Nombre original al subir
    full_path = Column(Text, nullable=False, index=True)  # Ruta completa en el sistema de archivos
    relative_path = Column(Text, nullable=False)  # Ruta relativa desde el directorio del usuario
    extension = Column(String(10), nullable=True, index=True)
    size_bytes = Column(BigInteger, nullable=False, default=0)
    mime_type = Column(String(100), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_modified = Column(DateTime, nullable=True)
    active = Column(Boolean, nullable=False, default=True)
    
    # Relaciones
    folder = relationship("FolderModel", back_populates="files")
    user = relationship("UserModel", back_populates="files")  # Asumiendo que existe UserModel
    
    def __repr__(self):
        return f"<FileModel(id={self.file_id}, name='{self.name}', path='{self.relative_path}')>"
