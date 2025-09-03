from fastapi import UploadFile, File
from app.application.Files.services.FileService import FileService


class FilesController:
    def __init__(self, service: FileService):
        self.service = service

    async def upload(self, file: UploadFile = File(...)):
        return self.service.upload_file(file)
    
    async def delete(self, file: str):
        return self.service.delete_file(file)
    
    async def download(self, file: str):
        return self.service.download_file(file)
