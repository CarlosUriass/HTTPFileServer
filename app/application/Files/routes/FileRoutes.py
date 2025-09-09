from fastapi import APIRouter, UploadFile, File, Depends, Form
from app.core.container import Container
from app.core.security import get_current_user
from app.application.Files.DTOs import schemas

container = Container()
files_controller = container.files_controller() 
router = APIRouter()

# ------------------- ARCHIVOS -------------------
@router.post("/list")
async def list_files_and_folders(
    request: schemas.ListRequest,
    username: str = Depends(get_current_user)
):
    """Endpoint unificado para listar archivos Y carpetas."""
    files = await files_controller.listFiles(username, request.path)
    folders = await files_controller.listFolders(username, request.path)
    # Devolvemos un objeto con ambas listas
    return {"files": files["files"], "folders": folders}

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    path: str = Form(""),
    username: str = Depends(get_current_user)
):
    return await files_controller.upload(file, username, path)

@router.get("/download/{filename}")
async def download_file(
    filename: str, 
    path: str,
    username: str = Depends(get_current_user)
):
    return await files_controller.download(filename, username, path)

@router.post("/delete") # Cambiado a POST para recibir body
async def delete_file(
    request: schemas.DeleteFileRequest,
    username: str = Depends(get_current_user)
):
    return await files_controller.removeFile(username, request.filename, request.path)

# ------------------- CARPETAS -------------------
@router.post("/folders/create")
async def create_folder(
    request: schemas.CreateFolderRequest,
    username: str = Depends(get_current_user)
):
    return await files_controller.createFolder(username, request.folder_name, request.path)

@router.patch("/folders/rename")
async def rename_folder(
    request: schemas.RenameFolderRequest,
    username: str = Depends(get_current_user)
):
    return await files_controller.renameFolder(username, request.folder_name, request.new_name, request.path)

@router.post("/folders/delete")
async def delete_folder(
    request: schemas.DeleteFolderRequest,
    username: str = Depends(get_current_user)
):
    return await files_controller.deleteFolder(username, request.folder_name, request.path)

# NOTA: Necesitarás añadir el método `deleteFolder` a tu controller y service.
# Te lo añado abajo.