import os
import shutil
from fastapi import UploadFile
from fastapi.responses import FileResponse

class FileService:
    def __init__(self, upload_dir: str):
        self.upload_dir = upload_dir
        os.makedirs(self.upload_dir, exist_ok=True)

    def upload_file(self, file: UploadFile):
        file_path = os.path.join(self.upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {"filename": file.filename, "status": "uploaded"}
    
    def delete_file(self, filename: str):
        file_path = os.path.join(self.upload_dir, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return {"filename": filename, "status": "deleted"}
        else:
            return {"filename": filename, "status": "not found"}
        
    def download_file(self, filename: str):
        file_path = os.path.join(self.upload_dir, filename)
        if os.path.exists(file_path):
            return FileResponse(
            path=file_path,
            filename=filename, 
            media_type="application/octet-stream")
        else:
            return  {"filename": filename, "status": "not found"}