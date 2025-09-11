from fastapi import APIRouter, Query, UploadFile, File, Depends, Form
from sqlalchemy.orm import Session
from app.core.container import Container
from app.core.database import get_db
from app.core.security import get_current_user
from app.application.Files.DTOs import schemas

container = Container()
files_controller = container.files_controller() 
router = APIRouter()

# ------------------- ARCHIVOS -------------------
@router.post("/list")
async def list_files_and_folders(
    request: schemas.ListRequest,
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Endpoint unificado para listar archivos Y carpetas."""
    files = await files_controller.listFiles(username, request.path)
    folders = await files_controller.listFolders(username, request.path, db)
    return {"files": files["files"], "folders": folders}

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    path: str = Form(""),
    username: str = Depends(get_current_user)
):
    return await files_controller.upload(file, username, path)

@router.post("/upload-with-path")
async def upload_file_with_path(
    file: UploadFile = File(...),
    path: str = Form(...),
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Endpoint para subir archivos con estructura de carpetas.
    
    El frontend debe enviar FormData con:
    - file: El archivo (File object)
    - path: La ruta completa de destino incluyendo subcarpetas
    
    Ejemplos de uso:
    - path: "proyectos/mi-proyecto/src/components/codigo.js"
    - path: "mi-proyecto/src/utils/helpers.js" 
    - path: "mi-proyecto/README.md"
    
    El backend creará automáticamente toda la estructura de directorios necesaria.
    """
    return await files_controller.upload_with_path(file, username, path, db)

@router.get("/download/{filename}") 
async def download_file_get(
    filename: str,
    path: str = Query(""), 
    username: str = Depends(get_current_user)
):
    return await files_controller.download(filename, username, path)

@router.post("/delete") 
async def delete_file(
    request: schemas.DeleteFileRequest,
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return await files_controller.removeFile(username, request.filename, request.path, db)

@router.patch("/rename")
async def rename_file(
    request: schemas.RenameFileRequest,
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Renombra un archivo en el directorio del usuario.
    
    Body JSON:
    {
        "filename": "archivo_actual.txt",
        "new_name": "archivo_nuevo.txt", 
        "path": "carpeta/subcarpeta" (opcional)
    }
    
    Respuesta exitosa:
    {
        "old_name": "archivo_actual.txt",
        "new_name": "archivo_nuevo.txt",
        "status": "renamed",
        "message": "Archivo renombrado de 'archivo_actual.txt' a 'archivo_nuevo.txt'"
    }
    """
    return await files_controller.renameFile(username, request.filename, request.new_name, request.path, db)

@router.get("/structure")
async def get_directory_structure(
    path: str = Query(""),
    username: str = Depends(get_current_user)
):
    """
    Obtiene la estructura jerárquica completa de archivos y carpetas del usuario.
    
    Query parameters:
    - path: Ruta base desde donde obtener la estructura (opcional, por defecto raíz del usuario)
    
    Útil para mostrar la estructura de archivos creada después de subir archivos con rutas.
    """
    return await files_controller.get_directory_structure(username, path)

# ------------------- CARPETAS -------------------
@router.post("/folders/create")
async def create_folder(
    request: schemas.CreateFolderRequest,
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return await files_controller.createFolder(username, request.folder_name, request.path, db, request.color)

@router.patch("/folders/rename")
async def rename_folder(
    request: schemas.RenameFolderRequest,
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return await files_controller.renameFolder(username, request.folder_name, request.new_name, request.path, db)

@router.post("/folders/delete")
async def delete_folder(
    request: schemas.DeleteFolderRequest,
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return await files_controller.deleteFolder(username, request.folder_name, request.path, db)
