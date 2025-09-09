from fastapi import HTTPException, Path, UploadFile
from fastapi.responses import FileResponse
from app.application.Files.services.FileService import FileService
from pathlib import Path

class FilesController:
    def __init__(self, service: FileService):
        self.service = service

    # ------------------- ARCHIVOS -------------------
    async def upload(self, file: UploadFile, username: str, path: str = ""):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.upload_file(file, user_dir)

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

    async def removeFile(self, username: str, filename: str, path: str = ""):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.remove_file(user_dir, filename)

    # ------------------- CARPETAS -------------------
    async def createFolder(self, username: str, folder_name: str, path: str = ""):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.create_folder(user_dir, folder_name)

    async def listFolders(self, username: str, path: str = ""):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.list_folders(user_dir)

    async def renameFolder(self, username: str, folder_name: str, new_name: str, path: str = ""):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.rename_folder(user_dir, folder_name, new_name)
    
    async def deleteFolder(self, username: str, folder_name: str, path: str = ""):
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.delete_folder(user_dir, folder_name)
