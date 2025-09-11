from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.infraestructure.database.models.folderModel import FolderModel
from datetime import datetime
from typing import List, Optional

class FolderRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_folder(self, user_id: int, name: str, parent_folder_id: Optional[int] = None, 
                     color: str = "") -> FolderModel:
        """
        Crea una nueva carpeta en la base de datos.
        """
        # Construir la ruta completa
        full_path = self._build_full_path(name, parent_folder_id)
        
        folder = FolderModel(
            user_id=user_id,
            parent_folder_id=parent_folder_id,
            name=name,
            full_path=full_path,
            color=color,
            created_at=datetime.utcnow()
        )
        
        self.db.add(folder)
        self.db.commit()
        self.db.refresh(folder)
        return folder

    def get_folder_by_path(self, user_id: int, full_path: str) -> Optional[FolderModel]:
        """
        Obtiene una carpeta por su ruta completa.
        """
        return self.db.query(FolderModel).filter(
            and_(
                FolderModel.user_id == user_id,
                FolderModel.full_path == full_path,
                FolderModel.active == True
            )
        ).first()

    def get_folder_by_id(self, folder_id: int, user_id: int) -> Optional[FolderModel]:
        """
        Obtiene una carpeta por su ID, verificando que pertenezca al usuario.
        """
        return self.db.query(FolderModel).filter(
            and_(
                FolderModel.folder_id == folder_id,
                FolderModel.user_id == user_id,
                FolderModel.active == True
            )
        ).first()

    def get_folders_by_parent(self, user_id: int, parent_folder_id: Optional[int] = None) -> List[FolderModel]:
        """
        Obtiene todas las carpetas hijas de una carpeta padre.
        Si parent_folder_id es None, obtiene las carpetas raíz.
        """
        return self.db.query(FolderModel).filter(
            and_(
                FolderModel.user_id == user_id,
                FolderModel.parent_folder_id == parent_folder_id,
                FolderModel.active == True
            )
        ).all()

    def get_folders_by_directory_path(self, user_id: int, directory_path: str = "") -> List[FolderModel]:
        """
        Obtiene todas las carpetas dentro de un directorio específico.
        Si directory_path está vacío, obtiene las carpetas raíz.
        """
        if not directory_path or directory_path == "." or directory_path == "":
            # Obtener carpetas raíz (sin padre)
            return self.get_folders_by_parent(user_id, None)
        else:
            # Obtener la carpeta padre por su ruta
            parent_folder = self.get_folder_by_path(user_id, directory_path)
            if parent_folder:
                return self.get_folders_by_parent(user_id, parent_folder.folder_id)
            else:
                return []

    def rename_folder(self, folder_id: int, user_id: int, new_name: str) -> Optional[FolderModel]:
        """
        Renombra una carpeta y actualiza las rutas de todas sus subcarpetas.
        """
        folder = self.get_folder_by_id(folder_id, user_id)
        if not folder:
            return None

        old_path = folder.full_path
        old_name = folder.name
        
        # Actualizar el nombre y la ruta de la carpeta
        folder.name = new_name
        folder.full_path = self._build_full_path(new_name, folder.parent_folder_id)
        folder.last_modified = datetime.utcnow()
        
        # Actualizar las rutas de todas las subcarpetas
        self._update_children_paths(folder, old_path)
        
        self.db.commit()
        self.db.refresh(folder)
        return folder

    def delete_folder(self, folder_id: int, user_id: int) -> bool:
        """
        Marca una carpeta como inactiva (soft delete) junto con todas sus subcarpetas.
        """
        folder = self.get_folder_by_id(folder_id, user_id)
        if not folder:
            return False

        # Marcar como inactiva la carpeta y todas sus subcarpetas recursivamente
        self._soft_delete_recursive(folder)
        
        self.db.commit()
        return True

    def get_user_folders_tree(self, user_id: int) -> List[FolderModel]:
        """
        Obtiene todas las carpetas del usuario organizadas jerárquicamente.
        """
        return self.db.query(FolderModel).filter(
            and_(
                FolderModel.user_id == user_id,
                FolderModel.active == True
            )
        ).order_by(FolderModel.full_path).all()

    def ensure_folder_path(self, user_id: int, full_path: str, color: str = "blue") -> FolderModel:
        """
        Asegura que exista una carpeta con la ruta especificada, creándola si es necesario.
        Crea recursivamente todas las carpetas padre que no existan.
        """
        # Verificar si la carpeta ya existe
        existing_folder = self.get_folder_by_path(user_id, full_path)
        if existing_folder:
            return existing_folder

        # Dividir la ruta en componentes
        path_parts = [part for part in full_path.split('/') if part.strip()]
        
        current_path = ""
        current_parent_id = None
        
        for part in path_parts:
            if current_path:
                current_path += f"/{part}"
            else:
                current_path = part
            
            # Verificar si esta parte del path existe
            folder = self.get_folder_by_path(user_id, current_path)
            if not folder:
                # Crear la carpeta
                folder = self.create_folder(user_id, part, current_parent_id, color)
            
            current_parent_id = folder.folder_id
        
        return folder

    def _build_full_path(self, name: str, parent_folder_id: Optional[int]) -> str:
        """
        Construye la ruta completa de una carpeta basada en su nombre y carpeta padre.
        """
        if parent_folder_id is None:
            return name
        
        parent = self.db.query(FolderModel).filter(FolderModel.folder_id == parent_folder_id).first()
        if parent:
            return f"{parent.full_path}/{name}"
        return name

    def _update_children_paths(self, folder: FolderModel, old_path: str):
        """
        Actualiza recursivamente las rutas de todas las subcarpetas cuando se renombra una carpeta padre.
        """
        children = self.db.query(FolderModel).filter(
            and_(
                FolderModel.parent_folder_id == folder.folder_id,
                FolderModel.active == True
            )
        ).all()
        
        for child in children:
            # Actualizar la ruta del hijo
            child.full_path = child.full_path.replace(old_path, folder.full_path, 1)
            child.last_modified = datetime.utcnow()
            
            # Recursivamente actualizar los hijos del hijo
            self._update_children_paths(child, old_path)

    def _soft_delete_recursive(self, folder: FolderModel):
        """
        Marca como inactiva una carpeta y todas sus subcarpetas recursivamente.
        """
        folder.active = False
        folder.last_modified = datetime.utcnow()
        
        # Marcar como inactivas todas las subcarpetas
        children = self.db.query(FolderModel).filter(
            and_(
                FolderModel.parent_folder_id == folder.folder_id,
                FolderModel.active == True
            )
        ).all()
        
        for child in children:
            self._soft_delete_recursive(child)