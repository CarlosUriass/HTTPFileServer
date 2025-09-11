import os
import shutil
from pathlib import Path
from fastapi import UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.infraestructure.database.repositories.folderRepository import FolderRepository
from app.infraestructure.database.repositories.fileRepository import FileRepository
from app.infraestructure.database.repositories.userRepository import UserRepository
from typing import Optional

class FileService:
    def __init__(self, upload_dir: str):
        self.upload_dir = upload_dir
        os.makedirs(self.upload_dir, exist_ok=True)
    
    def _get_repositories(self, db: Session):
        """Helper method to get repository instances"""
        return (
            FolderRepository(db),
            FileRepository(db), 
            UserRepository(db)
        )

    def ensure_user_dir(self, username: str, path: str = ""):
        user_dir = os.path.join(self.upload_dir, username, path)
        os.makedirs(user_dir, exist_ok=True)
        return user_dir

    # ------------------- ARCHIVOS -------------------
    def upload_file(self, file: UploadFile, user_dir: str):
        file_path = os.path.join(user_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {"filename": file.filename, "status": "uploaded"}

    def upload_file_with_path(self, file: UploadFile, username: str, full_path: str, db: Session):
        """
        Sube un archivo con la ruta completa especificada, creando directorios si es necesario.
        Integra con la base de datos para registrar carpetas y archivos.
        
        Args:
            file: El archivo a subir
            username: El nombre del usuario
            full_path: La ruta completa incluyendo subcarpetas (ej: "proyectos/mi-proyecto/src/components/codigo.js")
            db: Sesión de base de datos
        
        Returns:
            Dict con información del archivo subido
        """
        folder_repo, file_repo, user_repo = self._get_repositories(db)
        
        # Validar que la ruta no esté vacía
        if not full_path or not full_path.strip():
            raise ValueError("La ruta no puede estar vacía")
        
        # Obtener el usuario
        user = user_repo.get_user_by_username(username)
        if not user:
            raise ValueError(f"Usuario '{username}' no encontrado")
        
        # Limpiar la ruta para evitar problemas de seguridad
        clean_path = full_path.strip()
        
        # Remover barra inicial si existe (para que sea una ruta relativa)
        if clean_path.startswith('/'):
            clean_path = clean_path[1:]
        
        # Normalizar la ruta y verificar seguridad
        clean_path = os.path.normpath(clean_path)
        
        # Rechazar rutas que contengan ../ para evitar path traversal
        if '..' in clean_path:
            raise ValueError("Ruta inválida por seguridad - no se permiten referencias a directorios padre")
        
        # Separar directorio y nombre de archivo
        directory_path = os.path.dirname(clean_path)
        filename = os.path.basename(clean_path)
        
        # Crear la estructura de directorios en el sistema de archivos
        user_base_dir = os.path.join(self.upload_dir, username)
        complete_file_path = os.path.join(user_base_dir, clean_path)
        
        # Verificar que la ruta final esté dentro del directorio del usuario (seguridad)
        user_base_dir_resolved = os.path.abspath(user_base_dir)
        complete_file_path_resolved = os.path.abspath(complete_file_path)
        
        if not complete_file_path_resolved.startswith(user_base_dir_resolved):
            raise ValueError("Ruta inválida - fuera del directorio permitido")
        
        file_directory = os.path.dirname(complete_file_path)
        os.makedirs(file_directory, exist_ok=True)
        
        # Registrar las carpetas en la base de datos si no existen
        folder_id = None
        if directory_path and directory_path != '.':
            folder = folder_repo.ensure_folder_path(user.user_id, directory_path)
            folder_id = folder.folder_id
        
        # Guardar el archivo físicamente
        file_size = 0
        with open(complete_file_path, "wb") as buffer:
            while content := file.file.read(1024):
                file_size += len(content)
                buffer.write(content)
        
        # Registrar el archivo en la base de datos
        file_model = file_repo.create_file(
            user_id=user.user_id,
            name=filename,
            original_name=file.filename,
            full_path=complete_file_path,
            relative_path=clean_path,
            size_bytes=file_size,
            folder_id=folder_id,
            mime_type=file.content_type
        )
        
        # Calcular la ruta relativa para la respuesta
        relative_path = os.path.relpath(complete_file_path, user_base_dir)
        relative_directory = os.path.relpath(file_directory, user_base_dir) if directory_path else ""
        
        return {
            "file_id": file_model.file_id,
            "filename": filename,
            "path": relative_path,
            "directory": relative_directory if relative_directory != "." else "",
            "size_bytes": file_size,
            "folder_id": folder_id,
            "status": "uploaded",
            "message": f"Archivo '{filename}' subido exitosamente en '{relative_directory}'"
        }

    def download_file(self, filename: str, user_dir: str):
        file_path = os.path.join(user_dir, filename)
        if os.path.exists(file_path):
            return FileResponse(path=file_path, filename=filename, media_type="application/octet-stream")
        return {"filename": filename, "status": "not found"}

    def list_archives(self, user_dir: str, extension: str = None):
        """
        Lista los archivos de un directorio con sus metadatos.
        
        Args:
            user_dir: Directorio del usuario
            extension: Filtro por extensión (opcional)
            
        Returns:
            Dict con lista de archivos y sus metadatos
        """
        import time
        from datetime import datetime
        
        files = []
        for file in os.listdir(user_dir):
            file_path = os.path.join(user_dir, file)
            if os.path.isfile(file_path):
                if extension is None or file.endswith(extension):
                    # Obtener metadatos del archivo
                    stat_info = os.stat(file_path)
                    
                    file_info = {
                        "name": file,
                        "size_bytes": stat_info.st_size,
                        "size_human": self._format_file_size(stat_info.st_size),
                        "last_modified": datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                        "created_at": datetime.fromtimestamp(stat_info.st_ctime).isoformat(),
                        "extension": os.path.splitext(file)[1].lower() if '.' in file else ""
                    }
                    files.append(file_info)
        
        # Ordenar archivos por fecha de modificación (más recientes primero)
        files.sort(key=lambda x: x["last_modified"], reverse=True)
        
        return {"files": files}

    def _format_file_size(self, size_bytes):
        """
        Convierte bytes a formato human-readable.
        """
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024.0 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f} {size_names[i]}"

    def get_directory_structure(self, username: str, base_path: str = ""):
        """
        Obtiene la estructura completa de directorios y archivos del usuario.
        
        Args:
            username: El nombre del usuario
            base_path: Ruta base desde donde empezar (opcional)
            
        Returns:
            Dict con la estructura jerárquica de archivos y carpetas
        """
        user_dir = os.path.join(self.upload_dir, username, base_path)
        
        if not os.path.exists(user_dir):
            return {"structure": {}, "message": "Directorio no encontrado"}
        
        def build_tree(path):
            """Función recursiva para construir el árbol de archivos"""
            tree = {}
            
            try:
                for item in os.listdir(path):
                    item_path = os.path.join(path, item)
                    
                    if os.path.isdir(item_path):
                        # Es un directorio
                        tree[item] = {
                            "type": "directory",
                            "children": build_tree(item_path)
                        }
                    else:
                        # Es un archivo
                        file_size = os.path.getsize(item_path)
                        tree[item] = {
                            "type": "file",
                            "size": file_size
                        }
            except PermissionError:
                pass
            
            return tree
        
        structure = build_tree(user_dir)
        return {
            "structure": structure,
            "base_path": base_path,
            "message": "Estructura obtenida exitosamente"
        }

    def remove_file(self, filepath: str, db: Session):
        """
        Elimina un archivo del sistema de archivos y la base de datos.
        Realiza soft delete en la base de datos.
        
        Args:
            filepath: Ruta completa del archivo a eliminar
            db: Sesión de base de datos
            
        Returns:
            Dict con el resultado de la operación
        """
        folder_repo, file_repo, user_repo = self._get_repositories(db)
        
        if not os.path.exists(filepath):
            return {"filepath": filepath, "status": "not found"}

        if not os.path.isfile(filepath):
            return {"filepath": filepath, "status": "not a file"}

        try:
            # Obtener información del usuario desde la ruta
            # Extraer username de la ruta del archivo
            path_parts = filepath.split(os.sep)
            files_index = -1
            for i, part in enumerate(path_parts):
                if part == 'files':
                    files_index = i
                    break
            
            if files_index != -1 and files_index + 1 < len(path_parts):
                username = path_parts[files_index + 1]
                
                # Obtener el usuario de la base de datos
                user = user_repo.get_user_by_username(username)
                if user:
                    # Calcular la ruta relativa
                    relative_path = os.path.relpath(filepath, os.path.join(self.upload_dir, username))
                    file_model = file_repo.get_file_by_path(user.user_id, relative_path)
                    
                    if file_model:
                        # Eliminar el archivo de la base de datos (soft delete)
                        file_repo.delete_file(file_model.file_id, user.user_id)
            
            # Eliminar el archivo físicamente
            os.remove(filepath)
            
            return {
                "filepath": filepath, 
                "status": "deleted",
                "message": f"Archivo eliminado: {os.path.basename(filepath)}"
            }
        except OSError as e:
            return {
                "filepath": filepath, 
                "status": "error", 
                "message": f"Error al eliminar: {str(e)}"
            }

    def rename_file(self, user_dir: str, filename: str, new_name: str, db: Session):
        """
        Renombra un archivo en el directorio del usuario.
        Actualiza tanto el sistema de archivos como la base de datos.
        
        Args:
            user_dir: Directorio del usuario
            filename: Nombre actual del archivo
            new_name: Nuevo nombre para el archivo
            db: Sesión de base de datos
            
        Returns:
            Dict con el resultado de la operación
        """
        folder_repo, file_repo, user_repo = self._get_repositories(db)
        old_path = os.path.join(user_dir, filename)
        new_path = os.path.join(user_dir, new_name)

        # Verificar que el archivo original existe
        if not os.path.exists(old_path):
            return {"filename": filename, "status": "not found"}

        # Verificar que es un archivo (no un directorio)
        if not os.path.isfile(old_path):
            return {"filename": filename, "status": "not a file"}

        # Verificar que el nuevo nombre no existe ya
        if os.path.exists(new_path):
            return {"new_name": new_name, "status": "already exists"}

        # Validar que el nuevo nombre no esté vacío
        if not new_name or not new_name.strip():
            return {"new_name": new_name, "status": "invalid name"}

        try:
            # Obtener información del usuario desde la ruta
            # Extraer username del user_dir
            username = os.path.basename(os.path.dirname(user_dir)) if user_dir.endswith('/') else os.path.basename(user_dir)
            
            # Obtener el usuario de la base de datos
            user = user_repo.get_user_by_username(username)
            if user:
                # Buscar el archivo en la base de datos
                relative_path = os.path.relpath(old_path, os.path.join(self.upload_dir, username))
                file_model = file_repo.get_file_by_path(user.user_id, relative_path)
                
                if file_model:
                    # Actualizar en la base de datos
                    file_repo.rename_file(file_model.file_id, user.user_id, new_name)
            
            # Renombrar el archivo físicamente
            os.rename(old_path, new_path)
            
            return {
                "old_name": filename, 
                "new_name": new_name, 
                "status": "renamed",
                "message": f"Archivo renombrado de '{filename}' a '{new_name}'"
            }
        except OSError as e:
            return {
                "filename": filename, 
                "new_name": new_name, 
                "status": "error", 
                "message": f"Error al renombrar: {str(e)}"
            }

    # ------------------- CARPETAS -------------------
    def create_folder(self, user_dir: str, folder_name: str, db: Session, color: str = ""):
        """
        Crea una nueva carpeta tanto en el sistema de archivos como en la base de datos.
        """
        folder_repo, file_repo, user_repo = self._get_repositories(db)
        folder_path = os.path.join(user_dir, folder_name)
        
        try:
            # Crear la carpeta físicamente
            os.makedirs(folder_path, exist_ok=True)
            
            # Obtener información del usuario desde la ruta
            username = os.path.basename(os.path.dirname(user_dir)) if user_dir.endswith('/') else os.path.basename(user_dir)
            
            # Obtener el usuario de la base de datos
            user = user_repo.get_user_by_username(username)

           
            if user:
                # Determinar la ruta relativa y carpeta padre
                base_user_dir = os.path.join(self.upload_dir, username)
                relative_dir = os.path.relpath(user_dir, base_user_dir)
                
                parent_folder_id = None
                if relative_dir and relative_dir != '.':
                    # Buscar la carpeta padre en la base de datos
                    parent_folder = folder_repo.get_folder_by_path(user.user_id, relative_dir)
                    if parent_folder:
                        parent_folder_id = parent_folder.folder_id
                
                # Registrar la carpeta en la base de datos
                full_folder_path = os.path.join(relative_dir, folder_name) if relative_dir != '.' else folder_name
        
                folder_model = folder_repo.create_folder(
                    user_id=user.user_id,
                    name=folder_name,
                    parent_folder_id=parent_folder_id,
                    color=color
                )
                
                

                return {
                    "folder_name": folder_name, 
                    "status": "created",
                    "folder_id": folder_model.folder_id,
                    "full_path": folder_model.full_path,
                    "color": folder_model.color
                }
            
            return {"folder_name": folder_name, "status": "created"}
            
        except OSError as e:
            return {"folder_name": folder_name, "status": "error", "message": f"Error al crear carpeta: {str(e)}"}

    def list_folders(self, user_dir: str, db: Session, username: str = None):
        """
        Lista las carpetas de un directorio con sus colores desde la base de datos.
        """
        folder_repo, file_repo, user_repo = self._get_repositories(db)
        
        # Obtener el username si no se proporciona
        if not username:
            # Extraer username de la ruta del directorio
            path_parts = user_dir.split(os.sep)
            files_index = -1
            for i, part in enumerate(path_parts):
                if part == 'files':
                    files_index = i
                    break
            
            if files_index != -1 and files_index + 1 < len(path_parts):
                username = path_parts[files_index + 1]
        
        folders = []
        
        if username:
            # Obtener el usuario de la base de datos
            user = user_repo.get_user_by_username(username)
            if user:
                # Calcular la ruta relativa del directorio
                base_user_dir = os.path.join(self.upload_dir, username)
                if user_dir == base_user_dir:
                    directory_path = ""
                else:
                    directory_path = os.path.relpath(user_dir, base_user_dir)
                
                # Obtener carpetas desde la base de datos
                db_folders = folder_repo.get_folders_by_directory_path(user.user_id, directory_path)
                
                # Crear un diccionario para búsqueda rápida
                db_folders_dict = {folder.name: folder for folder in db_folders}
        
        # Listar carpetas del sistema de archivos
        for item in os.listdir(user_dir):
            folder_path = os.path.join(user_dir, item)
            if os.path.isdir(folder_path):
                # Buscar el color en la base de datos
                folder_data = {"name": item, "color": "blue"}  # color por defecto
                
                if username and item in db_folders_dict:
                    folder_data["color"] = db_folders_dict[item].color
                    folder_data["folder_id"] = db_folders_dict[item].folder_id
                
                folders.append(folder_data)
        
        return folders

    def rename_folder(self, user_dir: str, folder_name: str, new_name: str, db: Session):
        """
        Renombra una carpeta tanto en el sistema de archivos como en la base de datos.
        """
        folder_repo, file_repo, user_repo = self._get_repositories(db)
        old_path = os.path.join(user_dir, folder_name)
        new_path = os.path.join(user_dir, new_name)

        if not os.path.exists(old_path):
            return {"folder_name": folder_name, "status": "not found"}

        if os.path.exists(new_path):
            return {"folder_name": new_name, "status": "already exists"}

        try:
            # Obtener información del usuario desde la ruta
            username = os.path.basename(os.path.dirname(user_dir)) if user_dir.endswith('/') else os.path.basename(user_dir)
            
            # Obtener el usuario de la base de datos
            user = user_repo.get_user_by_username(username)
            if user:
                # Determinar la ruta relativa de la carpeta
                base_user_dir = os.path.join(self.upload_dir, username)
                relative_dir = os.path.relpath(user_dir, base_user_dir)
                full_folder_path = os.path.join(relative_dir, folder_name) if relative_dir != '.' else folder_name
                
                # Buscar la carpeta en la base de datos
                folder_model = folder_repo.get_folder_by_path(user.user_id, full_folder_path)
                if folder_model:
                    # Renombrar en la base de datos
                    folder_repo.rename_folder(folder_model.folder_id, user.user_id, new_name)
            
            # Renombrar físicamente
            os.rename(old_path, new_path)
            return {"old_name": folder_name, "new_name": new_name, "status": "renamed"}
            
        except OSError as e:
            return {"folder_name": folder_name, "status": "error", "message": f"Error al renombrar: {str(e)}"}
    
    def delete_folder(self, user_dir: str, folder_name: str, db: Session):
        """
        Elimina una carpeta tanto del sistema de archivos como de la base de datos (soft delete).
        """
        folder_repo, file_repo, user_repo = self._get_repositories(db)
        folder_path = os.path.join(user_dir, folder_name)
        
        try:
            # Obtener información del usuario desde la ruta
            username = os.path.basename(os.path.dirname(user_dir)) if user_dir.endswith('/') else os.path.basename(user_dir)
            
            # Obtener el usuario de la base de datos
            user = user_repo.get_user_by_username(username)
            if user:
                # Determinar la ruta relativa de la carpeta
                base_user_dir = os.path.join(self.upload_dir, username)
                relative_dir = os.path.relpath(user_dir, base_user_dir)
                full_folder_path = os.path.join(relative_dir, folder_name) if relative_dir != '.' else folder_name
                
                # Buscar la carpeta en la base de datos
                folder_model = folder_repo.get_folder_by_path(user.user_id, full_folder_path)
                if folder_model:
                    # Hacer soft delete en la base de datos (esto marcará como inactivos todos los archivos y subcarpetas)
                    folder_repo.delete_folder(folder_model.folder_id, user.user_id)
            
            # Eliminar físicamente si existe
            if os.path.exists(folder_path) and os.path.isdir(folder_path):
                shutil.rmtree(folder_path)  
                return {"folder": folder_name, "status": "deleted"}
            else:
                return {"folder": folder_name, "status": "not found"}
                
        except OSError as e:
            return {"folder": folder_name, "status": "error", "message": f"Error al eliminar: {str(e)}"}
