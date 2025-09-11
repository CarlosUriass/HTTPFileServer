import os
from fastapi import HTTPException, Path, UploadFile, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.application.Files.services.FileService import FileService
from pathlib import Path

class FilesController:
    def __init__(self, service: FileService):
        self.service = service

    # ------------------- ARCHIVOS -------------------
    async def upload(self, file: UploadFile, username: str, path: str = ""):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.upload_file(file, user_dir)

    async def upload_with_path(self, file: UploadFile, username: str, full_path: str, db: Session = Depends(get_db)):
        """
        Sube un archivo con la ruta completa especificada, creando directorios si es necesario.
        
        Args:
            file: El archivo a subir
            username: El nombre del usuario  
            full_path: La ruta completa incluyendo subcarpetas (ej: "proyectos/mi-proyecto/src/components/codigo.js")
            db: Sesión de base de datos
        
        Returns:
            Dict con información del archivo subido
        """
        return self.service.upload_file_with_path(file, username, full_path, db)

    async def download(self, filename: str, username: str, path: str = ""):
        user_dir = self.service.ensure_user_dir(username, path)

        file_path = Path(user_dir) / filename

        if not file_path.exists() or not file_path.is_file():
            raise HTTPException(status_code=404, detail="Archivo no encontrado")

        return FileResponse(
            path=str(file_path),
            media_type="application/octet-stream",
            filename=filename
        )

    async def listFiles(self, username: str, path: str = "", extension: str = None):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.list_archives(user_dir, extension)

    async def removeFile(self, username: str, filename: str, path: str = "", db: Session = Depends(get_db)):
        user_dir = self.service.ensure_user_dir(username, path)
        filepath = os.path.join(user_dir, filename)
        return self.service.remove_file(filepath, db)

    async def renameFile(self, username: str, filename: str, new_name: str, path: str = "", db: Session = Depends(get_db)):
        """
        Renombra un archivo en el directorio del usuario.
        
        Args:
            username: El nombre del usuario
            filename: Nombre actual del archivo
            new_name: Nuevo nombre para el archivo
            path: Ruta dentro del directorio del usuario (opcional)
            db: Sesión de base de datos
            
        Returns:
            Dict con el resultado de la operación
        """
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.rename_file(user_dir, filename, new_name, db)

    async def get_directory_structure(self, username: str, base_path: str = ""):
        """
        Obtiene la estructura completa de directorios y archivos del usuario.
        """
        return self.service.get_directory_structure(username, base_path)

    # ------------------- CARPETAS -------------------
    async def createFolder(self, username: str, folder_name: str, path: str = "", db: Session = Depends(get_db), color: str = ""):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.create_folder(user_dir, folder_name, db, color)

    async def listFolders(self, username: str, path: str = "", db: Session = Depends(get_db)):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.list_folders(user_dir, db, username)

    async def renameFolder(self, username: str, folder_name: str, new_name: str, path: str = "", db: Session = Depends(get_db)):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.rename_folder(user_dir, folder_name, new_name, db)
    
    async def deleteFolder(self, username: str, folder_name: str, path: str = "", db: Session = Depends(get_db)):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.delete_folder(user_dir, folder_name, db)
