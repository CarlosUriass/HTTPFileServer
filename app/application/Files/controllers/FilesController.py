from fastapi import UploadFile
from app.application.Files.services.FileService import FileService

class FilesController:
    def __init__(self, service: FileService):
        self.service = service

    async def upload(self, file: UploadFile, username: str):
        user_dir = self.service.ensure_user_dir(username)
        return self.service.upload_file(file, user_dir)

    async def download(self, file: str, username: str):
        user_dir = self.service.ensure_user_dir(username)
        return self.service.download_file(file, user_dir)
    
    async def listFiles(self, username: str):
        user_dir = self.service.ensure_user_dir(username)
        return self.service.list_archives(user_dir)

    async def listFiles(self, username: str, extention: str):
        user_dir = self.service.ensure_user_dir(username)
        return self.service.list_archives(user_dir, extention)
    
    async def removeFile(self, username: str, file: str):
        user_dir = self.service.ensure_user_dir(username)
        return self.service.delete_file(user_dir)
    
    async def createFolder(self, username: str, folder_name: str):
        user_dir = self.service.ensure_user_dir(username)
        return self.service.create_folder(user_dir, folder_name)
    
    async def listFolders(self, username: str):
        user_dir = self.service.ensure_user_dir(username)
        return self.service.list_folders(user_dir)
