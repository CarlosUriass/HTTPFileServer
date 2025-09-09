import os
import shutil
from fastapi import UploadFile
from fastapi.responses import FileResponse

class FileService:
    def __init__(self, upload_dir: str):
        self.upload_dir = upload_dir
        os.makedirs(self.upload_dir, exist_ok=True)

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

    def download_file(self, filename: str, user_dir: str):
        file_path = os.path.join(user_dir, filename)
        if os.path.exists(file_path):
            return FileResponse(path=file_path, filename=filename, media_type="application/octet-stream")
        return {"filename": filename, "status": "not found"}

    def list_archives(self, user_dir: str, extension: str = None):
        files = []
        for file in os.listdir(user_dir):
            if os.path.isfile(os.path.join(user_dir, file)):
                if extension is None or file.endswith(extension):
                    files.append(file)
        return {"files": files}

    def remove_file(self, user_dir: str, filename: str):
        file_path = os.path.join(user_dir, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return {"filename": filename, "status": "deleted"}
        return {"filename": filename, "status": "not found"}

    # ------------------- CARPETAS -------------------
    def create_folder(self, user_dir: str, folder_name: str):
        folder_path = os.path.join(user_dir, folder_name)
        os.makedirs(folder_path, exist_ok=True)
        return {"folder_name": folder_name, "status": "created"}

    def list_folders(self, user_dir: str, base_color: str = "blue"):
        folders = []
        for item in os.listdir(user_dir):
            folder_path = os.path.join(user_dir, item)
            if os.path.isdir(folder_path):
                folders.append({"name": item, "color": base_color})
        return folders

    def rename_folder(self, user_dir: str, folder_name: str, new_name: str):
        old_path = os.path.join(user_dir, folder_name)
        new_path = os.path.join(user_dir, new_name)

        if not os.path.exists(old_path):
            return {"folder_name": folder_name, "status": "not found"}

        if os.path.exists(new_path):
            return {"folder_name": new_name, "status": "already exists"}

        os.rename(old_path, new_path)
        return {"old_name": folder_name, "new_name": new_name, "status": "renamed"}
    
    def delete_folder(self, user_dir: str, folder_name: str):
        folder_path = os.path.join(user_dir, folder_name)
        if os.path.exists(folder_path) and os.path.isdir(folder_path):
            shutil.rmtree(folder_path)  
            return {"folder": folder_name, "status": "deleted"}
        return {"folder": folder_name, "status": "not found"}
