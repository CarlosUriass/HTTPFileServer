from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.infraestructure.database.models.fileModel import FileModel
from app.infraestructure.database.models.folderModel import FolderModel
from datetime import datetime
from typing import List, Optional
import os

class FileRepository:
    """
    Repositorio para la gestión de datos de archivos en la base de datos.
    
    Esta clase maneja todas las operaciones de acceso a datos relacionadas
    con archivos, incluyendo registro, consultas, actualizaciones y
    eliminaciones lógicas. Mantiene la integridad referencial con
    usuarios y carpetas.
    """
    
    def __init__(self, db: Session):
        self.db = db

    def create_file(self, user_id: int, name: str, original_name: str, full_path: str, 
                   relative_path: str, size_bytes: int, folder_id: Optional[int] = None, 
                   mime_type: Optional[str] = None) -> FileModel:
        """
        Registra un nuevo archivo en la base de datos con metadatos completos.
        
        Crea un registro completo del archivo incluyendo información de usuario,
        ubicación, tamaño, tipo MIME y relación con carpetas. Extrae
        automáticamente la extensión del archivo y asigna timestamps.
        
        Args:
            user_id: ID del usuario propietario del archivo
            name: Nombre final del archivo en el sistema
            original_name: Nombre original del archivo subido
            full_path: Ruta completa física del archivo en el servidor
            relative_path: Ruta relativa dentro del directorio del usuario
            size_bytes: Tamaño del archivo en bytes
            folder_id: ID de la carpeta contenedora (opcional)
            mime_type: Tipo MIME del archivo (opcional)
            
        Returns:
            FileModel del archivo recién registrado con ID asignado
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
        Obtiene un archivo por su ruta relativa dentro del directorio del usuario.
        
        Busca un archivo específico utilizando la combinación de usuario y
        ruta relativa, considerando solo archivos activos (no eliminados).
        Útil para operaciones de descarga y verificación de existencia.
        
        Args:
            user_id: ID del usuario propietario del archivo
            relative_path: Ruta relativa del archivo dentro del directorio del usuario
            
        Returns:
            FileModel si el archivo existe y está activo, None en caso contrario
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
        Obtiene un archivo por su ID verificando pertenencia al usuario.
        
        Busca un archivo específico por su identificador único,
        validando que pertenezca al usuario solicitante y que
        esté activo en el sistema.
        
        Args:
            file_id: Identificador único del archivo
            user_id: ID del usuario para verificar propiedad
            
        Returns:
            FileModel si el archivo existe y pertenece al usuario, None en caso contrario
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
        Obtiene todos los archivos activos de una carpeta específica.
        
        Retorna una lista de archivos contenidos en la carpeta especificada.
        Si folder_id es None, obtiene los archivos ubicados en la raíz
        del directorio del usuario (sin carpeta padre).
        
        Args:
            user_id: ID del usuario propietario de los archivos
            folder_id: ID de la carpeta contenedora (None para archivos en raíz)
            
        Returns:
            Lista de FileModel con todos los archivos activos de la carpeta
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
