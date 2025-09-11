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
    """
    Endpoint unificado para listar archivos y carpetas.
    
    Proporciona una vista completa del contenido de un directorio,
    combinando tanto archivos como carpetas en una sola respuesta.
    Útil para interfaces de usuario que necesitan mostrar todo el
    contenido de una carpeta de manera unificada.
    
    Args:
        request: Objeto con la ruta del directorio a listar
        username: Usuario autenticado obtenido del token JWT
        db: Sesión de base de datos para consultas
        
    Returns:
        Dict con listas separadas de archivos y carpetas con metadatos
    """
    files = await files_controller.listFiles(username, request.path)
    folders = await files_controller.listFolders(username, request.path, db)
    return {"files": files["files"], "folders": folders}

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    path: str = Form(""),
    username: str = Depends(get_current_user)
):
    """
    Endpoint para subida simple de archivos a un directorio específico.
    
    Permite subir archivos a un directorio existente del usuario
    sin crear estructura de carpetas adicional. Ideal para subidas
    directas a carpetas ya existentes en el sistema.
    
    Args:
        file: Archivo a subir desde el formulario HTTP
        path: Ruta del directorio destino dentro del espacio del usuario
        username: Usuario autenticado obtenido del token JWT
        
    Returns:
        Dict con información del archivo subido y su ubicación final
    """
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
    """
    Endpoint para descarga de archivos del sistema.
    
    Permite descargar archivos almacenados en el directorio del usuario,
    devolviendo el archivo como respuesta HTTP para descarga directa
    en el navegador o aplicación cliente.
    
    Args:
        filename: Nombre del archivo a descargar
        path: Ruta del directorio donde se encuentra el archivo (query param)
        username: Usuario autenticado obtenido del token JWT
        
    Returns:
        FileResponse: Archivo para descarga directa
        
    Raises:
        HTTPException 404: Si el archivo no existe o no es accesible
    """
    return await files_controller.download(filename, username, path)

@router.post("/delete") 
async def delete_file(
    request: schemas.DeleteFileRequest,
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Endpoint para eliminación de archivos del sistema.
    
    Elimina físicamente el archivo del sistema de archivos y
    marca el registro en la base de datos como eliminado (soft delete).
    Esta operación es irreversible a nivel de archivo físico.
    
    Args:
        request: Objeto con nombre del archivo y ruta a eliminar
        username: Usuario autenticado obtenido del token JWT
        db: Sesión de base de datos para transacciones
        
    Returns:
        Dict con el resultado de la operación de eliminación
    """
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
    """
    Endpoint para creación de nuevas carpetas.
    
    Crea una nueva carpeta tanto en el sistema de archivos como
    en la base de datos con metadatos adicionales como color
    personalizado para la interfaz de usuario.
    
    Args:
        request: Objeto con nombre, ruta y color de la nueva carpeta
        username: Usuario autenticado obtenido del token JWT
        db: Sesión de base de datos para transacciones
        
    Returns:
        Dict con el resultado de la creación y detalles de la carpeta
    """

    return await files_controller.createFolder(username, request.folder_name, request.path, db, request.color)

@router.patch("/folders/rename")
async def rename_folder(
    request: schemas.RenameFolderRequest,
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Endpoint para renombrado de carpetas existentes.
    
    Cambia el nombre de una carpeta actualizando tanto la estructura
    física del sistema de archivos como los registros en la base de
    datos, manteniendo la integridad de la jerarquía.
    
    Args:
        request: Objeto con nombre actual, nuevo nombre y ruta de la carpeta
        username: Usuario autenticado obtenido del token JWT
        db: Sesión de base de datos para transacciones
        
    Returns:
        Dict con el resultado de la operación de renombrado
    """
    return await files_controller.renameFolder(username, request.folder_name, request.new_name, request.path, db)

@router.post("/folders/delete")
async def delete_folder(
    request: schemas.DeleteFolderRequest,
    username: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Endpoint para eliminación de carpetas y su contenido.
    
    Elimina físicamente la carpeta y todo su contenido del sistema
    de archivos, y marca los registros en la base de datos como
    eliminados (soft delete). Esta operación es irreversible.
    
    Args:
        request: Objeto con nombre y ruta de la carpeta a eliminar
        username: Usuario autenticado obtenido del token JWT
        db: Sesión de base de datos para transacciones
        
    Returns:
        Dict con el resultado de la operación de eliminación
    """
    return await files_controller.deleteFolder(username, request.folder_name, request.path, db)
