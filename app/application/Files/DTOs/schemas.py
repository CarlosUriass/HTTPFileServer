from pydantic import BaseModel
from typing import Optional

class BaseRequest(BaseModel):
    """
    Esquema base para peticiones relacionadas con archivos y carpetas.
    
    Proporciona la estructura común que incluye la ruta opcional
    para especificar la ubicación dentro del directorio del usuario
    donde se realizará la operación.
    """
    path: Optional[str] = ""  # Ruta relativa dentro del directorio del usuario

# --- Carpetas ---
class ListRequest(BaseRequest):
    """
    Esquema para peticiones de listado de contenido de directorios.
    
    Utiliza únicamente la ruta base para especificar qué directorio
    listar, retornando tanto archivos como carpetas del directorio.
    """
    pass

class CreateFolderRequest(BaseRequest):
    """
    Esquema para peticiones de creación de nuevas carpetas.
    
    Define los parámetros necesarios para crear una carpeta incluyendo
    nombre, ubicación y color personalizado para la interfaz de usuario.
    """
    folder_name: str           # Nombre de la nueva carpeta a crear
    color: Optional[str] = "blue"  # Color personalizado para la interfaz (azul por defecto)

class RenameFolderRequest(BaseRequest):
    """
    Esquema para peticiones de renombrado de carpetas existentes.
    
    Especifica tanto el nombre actual de la carpeta como el nuevo
    nombre deseado, junto con la ruta donde se encuentra.
    """
    folder_name: str  # Nombre actual de la carpeta a renombrar
    new_name: str     # Nuevo nombre que se asignará a la carpeta

class DeleteFolderRequest(BaseRequest):
    """
    Esquema para peticiones de eliminación de carpetas.
    
    Define los parámetros necesarios para eliminar una carpeta
    y todo su contenido del sistema de archivos y base de datos.
    """
    folder_name: str  # Nombre de la carpeta a eliminar

# --- Archivos ---
class DeleteFileRequest(BaseRequest):
    """
    Esquema para peticiones de eliminación de archivos.
    
    Especifica el archivo a eliminar junto con su ubicación
    dentro del directorio del usuario.
    """
    filename: str  # Nombre del archivo a eliminar

class RenameFileRequest(BaseRequest):
    """
    Esquema para peticiones de renombrado de archivos.
    
    Define tanto el nombre actual del archivo como el nuevo nombre
    deseado, manteniendo la misma ubicación en el directorio.
    """
    filename: str  # Nombre actual del archivo a renombrar
    new_name: str  # Nuevo nombre que se asignará al archivo

class UploadFileWithPathRequest(BaseModel):
    """
    Esquema para subida de archivos con ruta completa especificada.
    
    Los datos reales se envían via FormData incluyendo el archivo
    y la ruta completa donde debe almacenarse, creando automáticamente
    la estructura de directorios necesaria.
    """
    pass  # Los datos vienen via FormData: file (archivo) y path (ruta completa)