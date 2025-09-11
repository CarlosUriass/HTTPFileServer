from pydantic import BaseModel
from typing import Optional

class BaseRequest(BaseModel):
    path: Optional[str] = ""

# --- Carpetas ---
class ListRequest(BaseRequest):
    pass

class CreateFolderRequest(BaseRequest):
    folder_name: str
    color: Optional[str] = "blue"

class RenameFolderRequest(BaseRequest):
    folder_name: str
    new_name: str

class DeleteFolderRequest(BaseRequest):
    folder_name: str

# --- Archivos ---
class DeleteFileRequest(BaseRequest):
    filename: str

class RenameFileRequest(BaseRequest):
    filename: str
    new_name: str

class UploadFileWithPathRequest(BaseModel):
    """Schema para subida de archivos con ruta completa"""
    pass  # Los datos vienen via FormData: file y path