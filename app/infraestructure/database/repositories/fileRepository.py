from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.infraestructure.database.models.fileModel import FileModel
from app.infraestructure.database.models.folderModel import FolderModel
from datetime import datetime
from typing import List, Optional
import os

class FileRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_file(self, user_id: int, name: str, original_name: str, full_path: str, 
                   relative_path: str, size_bytes: int, folder_id: Optional[int] = None, 
                   mime_type: Optional[str] = None) -> FileModel:
        """
        Registra un nuevo archivo en la base de datos.
        """
        # Extraer la extensión del archivo
        extension = os.path.splitext(name)[1].lower() if '.' in name else None
        if extension and extension.startswith('.'):
            extension = extension[1:]  # Remover el punto inicial
        
        file_model = FileModel(
            user_id=user_id,
            folder_id=folder_id,
            name=name,
            original_name=original_name,
            full_path=full_path,
            relative_path=relative_path,
            extension=extension,
            size_bytes=size_bytes,
            mime_type=mime_type,
            created_at=datetime.utcnow()
        )
        
        self.db.add(file_model)
        self.db.commit()
        self.db.refresh(file_model)
        return file_model

    def get_file_by_path(self, user_id: int, relative_path: str) -> Optional[FileModel]:
        """
        Obtiene un archivo por su ruta relativa.
        """
        return self.db.query(FileModel).filter(
            and_(
                FileModel.user_id == user_id,
                FileModel.relative_path == relative_path,
                FileModel.active == True
            )
        ).first()

    def get_file_by_id(self, file_id: int, user_id: int) -> Optional[FileModel]:
        """
        Obtiene un archivo por su ID, verificando que pertenezca al usuario.
        """
        return self.db.query(FileModel).filter(
            and_(
                FileModel.file_id == file_id,
                FileModel.user_id == user_id,
                FileModel.active == True
            )
        ).first()

    def get_files_by_folder(self, user_id: int, folder_id: Optional[int] = None) -> List[FileModel]:
        """
        Obtiene todos los archivos de una carpeta.
        Si folder_id es None, obtiene los archivos en la raíz.
        """
        return self.db.query(FileModel).filter(
            and_(
                FileModel.user_id == user_id,
                FileModel.folder_id == folder_id,
                FileModel.active == True
            )
        ).all()

    def get_files_by_extension(self, user_id: int, extension: str) -> List[FileModel]:
        """
        Obtiene todos los archivos del usuario con una extensión específica.
        """
        return self.db.query(FileModel).filter(
            and_(
                FileModel.user_id == user_id,
                FileModel.extension == extension.lower(),
                FileModel.active == True
            )
        ).all()

    def rename_file(self, file_id: int, user_id: int, new_name: str) -> Optional[FileModel]:
        """
        Renombra un archivo en la base de datos.
        """
        file_model = self.get_file_by_id(file_id, user_id)
        if not file_model:
            return None

        # Actualizar el nombre y la extensión
        old_name = file_model.name
        file_model.name = new_name
        
        # Actualizar la extensión
        extension = os.path.splitext(new_name)[1].lower() if '.' in new_name else None
        if extension and extension.startswith('.'):
            extension = extension[1:]
        file_model.extension = extension
        
        # Actualizar las rutas
        directory = os.path.dirname(file_model.relative_path)
        if directory and directory != '.':
            file_model.relative_path = f"{directory}/{new_name}"
        else:
            file_model.relative_path = new_name
        
        # Actualizar la ruta completa (asumiendo que el directorio físico no cambia)
        file_model.full_path = os.path.join(os.path.dirname(file_model.full_path), new_name)
        file_model.last_modified = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(file_model)
        return file_model

    def delete_file(self, file_id: int, user_id: int) -> bool:
        """
        Marca un archivo como inactivo (soft delete).
        """
        file_model = self.get_file_by_id(file_id, user_id)
        if not file_model:
            return False

        file_model.active = False
        file_model.last_modified = datetime.utcnow()
        
        self.db.commit()
        return True

    def move_file_to_folder(self, file_id: int, user_id: int, new_folder_id: Optional[int], 
                           new_relative_path: str, new_full_path: str) -> Optional[FileModel]:
        """
        Mueve un archivo a una nueva carpeta.
        """
        file_model = self.get_file_by_id(file_id, user_id)
        if not file_model:
            return None

        file_model.folder_id = new_folder_id
        file_model.relative_path = new_relative_path
        file_model.full_path = new_full_path
        file_model.last_modified = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(file_model)
        return file_model

    def get_user_files_by_folder_path(self, user_id: int, folder_path: str = "") -> List[FileModel]:
        """
        Obtiene todos los archivos del usuario en una ruta de carpeta específica.
        """
        if folder_path:
            # Archivos que están en subcarpetas de la ruta especificada
            pattern = f"{folder_path}/%"
            return self.db.query(FileModel).filter(
                and_(
                    FileModel.user_id == user_id,
                    FileModel.relative_path.like(pattern),
                    FileModel.active == True
                )
            ).all()
        else:
            # Archivos en la raíz (sin barras en relative_path)
            return self.db.query(FileModel).filter(
                and_(
                    FileModel.user_id == user_id,
                    ~FileModel.relative_path.contains('/'),
                    FileModel.active == True
                )
            ).all()

    def get_user_storage_stats(self, user_id: int) -> dict:
        """
        Obtiene estadísticas de almacenamiento del usuario.
        """
        files = self.db.query(FileModel).filter(
            and_(
                FileModel.user_id == user_id,
                FileModel.active == True
            )
        ).all()
        
        total_files = len(files)
        total_size = sum(file.size_bytes for file in files)
        
        # Agrupar por extensión
        extensions = {}
        for file in files:
            ext = file.extension or 'sin_extension'
            if ext not in extensions:
                extensions[ext] = {'count': 0, 'size': 0}
            extensions[ext]['count'] += 1
            extensions[ext]['size'] += file.size_bytes
        
        return {
            'total_files': total_files,
            'total_size_bytes': total_size,
            'extensions': extensions
        }

    def search_files(self, user_id: int, search_term: str) -> List[FileModel]:
        """
        Busca archivos por nombre.
        """
        search_pattern = f"%{search_term}%"
        return self.db.query(FileModel).filter(
            and_(
                FileModel.user_id == user_id,
                FileModel.name.ilike(search_pattern),
                FileModel.active == True
            )
        ).all()
