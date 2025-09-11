import os
from fastapi import HTTPException, Path, UploadFile, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.application.Files.services.FileService import FileService
from pathlib import Path

class FilesController:
    """
    Controlador para la gestión de archivos y carpetas del sistema.
    
    Este controlador maneja todas las operaciones HTTP relacionadas con archivos
    y carpetas, incluyendo subida, descarga, listado, eliminación y renombrado.
    Actúa como capa de presentación que recibe las peticiones HTTP y las
    delega al servicio correspondiente para procesamiento.
    """
    
    def __init__(self, service: FileService):
        self.service = service

    # ------------------- ARCHIVOS -------------------
    async def upload(self, file: UploadFile, username: str, path: str = ""):
        """
        Sube un archivo al directorio del usuario especificado.
        
        Recibe un archivo desde una petición HTTP y lo almacena en el
        directorio correspondiente al usuario, creando la estructura
        de carpetas necesaria si no existe.
        
        Args:
            file: Archivo a subir desde la petición HTTP
            username: Nombre del usuario propietario del archivo
            path: Ruta relativa dentro del directorio del usuario (opcional)
            
        Returns:
            Dict con información del archivo subido
        """
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.upload_file(file, user_dir)

    async def upload_with_path(self, file: UploadFile, username: str, full_path: str, db: Session = Depends(get_db)):
        """
        Sube un archivo con la ruta completa especificada, creando directorios si es necesario.
        
        Args:
            file: El archivo a subir
            username: El nombre del usuario  
            full_path: La ruta completa incluyendo subcarpetas (ej: "proyectos/mi-proyecto/src/components/codigo.js")
            db: Sesión de base de datos
        
        Returns:
            Dict con información del archivo subido
        """
        return self.service.upload_file_with_path(file, username, full_path, db)

    async def download(self, filename: str, username: str, path: str = ""):
        """
        Descarga un archivo del directorio del usuario.
        
        Localiza el archivo solicitado en el directorio del usuario y
        lo retorna como respuesta HTTP para descarga, verificando que
        el archivo exista y sea accesible.
        
        Args:
            filename: Nombre del archivo a descargar
            username: Nombre del usuario propietario del archivo
            path: Ruta relativa dentro del directorio del usuario (opcional)
            
        Returns:
            FileResponse: Respuesta HTTP con el archivo para descarga
            
        Raises:
            HTTPException: Si el archivo no existe o no es accesible
        """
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
        """
        Lista todos los archivos del directorio del usuario con metadatos.
        
        Obtiene una lista completa de archivos en el directorio especificado
        con información detallada como tamaño, fechas de modificación y
        tipo de archivo. Permite filtrar por extensión específica.
        
        Args:
            username: Nombre del usuario propietario del directorio
            path: Ruta relativa dentro del directorio del usuario (opcional)
            extension: Filtro por extensión de archivo (opcional, ej: ".pdf")
            
        Returns:
            Dict con lista de archivos y sus metadatos completos
        """
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.list_archives(user_dir, extension)

    async def removeFile(self, username: str, filename: str, path: str = "", db: Session = Depends(get_db)):
        """
        Elimina un archivo del sistema de archivos y la base de datos.
        
        Realiza la eliminación física del archivo del disco y marca el
        registro en la base de datos como eliminado (soft delete),
        manteniendo la trazabilidad histórica.
        
        Args:
            username: Nombre del usuario propietario del archivo
            filename: Nombre del archivo a eliminar
            path: Ruta relativa dentro del directorio del usuario (opcional)
            db: Sesión de base de datos para transacciones
            
        Returns:
            Dict con el resultado de la operación de eliminación
        """
        user_dir = self.service.ensure_user_dir(username, path)
        filepath = os.path.join(user_dir, filename)
        return self.service.remove_file(filepath, db)

    async def renameFile(self, username: str, filename: str, new_name: str, path: str = "", db: Session = Depends(get_db)):
        """
        Renombra un archivo en el directorio del usuario.
        
        Args:
            username: El nombre del usuario
            filename: Nombre actual del archivo
            new_name: Nuevo nombre para el archivo
            path: Ruta dentro del directorio del usuario (opcional)
            db: Sesión de base de datos
            
        Returns:
            Dict con el resultado de la operación
        """
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.rename_file(user_dir, filename, new_name, db)

    async def get_directory_structure(self, username: str, base_path: str = ""):
        """
        Obtiene la estructura completa de directorios y archivos del usuario.
        
        Construye y retorna una representación jerárquica completa del
        sistema de archivos del usuario, mostrando tanto archivos como
        carpetas organizados en estructura de árbol.
        
        Args:
            username: Nombre del usuario propietario del directorio
            base_path: Ruta base desde donde comenzar el escaneo (opcional)
            
        Returns:
            Dict con la estructura jerárquica completa de archivos y carpetas
        """
        return self.service.get_directory_structure(username, base_path)

    # ------------------- CARPETAS -------------------
    async def createFolder(self, username: str, folder_name: str, path: str = "", db: Session = Depends(get_db), color: str = ""):
        """
        Crea una nueva carpeta en el directorio del usuario.
        
        Genera una nueva carpeta tanto en el sistema de archivos como
        en la base de datos con metadatos adicionales como color
        personalizado para la interfaz de usuario.
        
        Args:
            username: Nombre del usuario propietario de la nueva carpeta
            folder_name: Nombre de la carpeta a crear
            path: Ruta relativa dentro del directorio del usuario (opcional)
            db: Sesión de base de datos para transacciones
            color: Color personalizado para la carpeta en la interfaz (opcional)
            
        Returns:
            Dict con el resultado de la operación y detalles de la carpeta creada
        """
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.create_folder(user_dir, folder_name, db, color)

    async def listFolders(self, username: str, path: str = "", db: Session = Depends(get_db)):
        """
        Lista todas las carpetas del directorio del usuario con metadatos.
        
        Obtiene una lista de todas las carpetas en el directorio especificado
        enriquecida con información adicional de la base de datos como
        colores personalizados y fechas de creación.
        
        Args:
            username: Nombre del usuario propietario del directorio
            path: Ruta relativa dentro del directorio del usuario (opcional)
            db: Sesión de base de datos para consultas
            
        Returns:
            Lista de carpetas con sus metadatos completos
        """
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.list_folders(user_dir, db, username)

    async def renameFolder(self, username: str, folder_name: str, new_name: str, path: str = "", db: Session = Depends(get_db)):
        """
        Renombra una carpeta en el directorio del usuario.
        
        Cambia el nombre de una carpeta actualizando tanto la estructura
        física del sistema de archivos como los registros en la base de
        datos, manteniendo la integridad de la jerarquía.
        
        Args:
            username: Nombre del usuario propietario de la carpeta
            folder_name: Nombre actual de la carpeta a renombrar
            new_name: Nuevo nombre que se asignará a la carpeta
            path: Ruta relativa dentro del directorio del usuario (opcional)
            db: Sesión de base de datos para transacciones
            
        Returns:
            Dict con el resultado de la operación de renombrado
        """
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.rename_folder(user_dir, folder_name, new_name, db)
    
    async def deleteFolder(self, username: str, folder_name: str, path: str = "", db: Session = Depends(get_db)):
        """
        Elimina una carpeta del sistema de archivos y la base de datos.
        
        Realiza la eliminación física de la carpeta y todo su contenido
        del disco, y marca los registros en la base de datos como
        eliminados (soft delete) para mantener trazabilidad.
        
        Args:
            username: Nombre del usuario propietario de la carpeta
            folder_name: Nombre de la carpeta a eliminar
            path: Ruta relativa dentro del directorio del usuario (opcional)
            db: Sesión de base de datos para transacciones
            
        Returns:
            Dict con el resultado de la operación de eliminación
        """
        user_dir = self.service.ensure_user_dir(username, path)
        return self.service.delete_folder(user_dir, folder_name, db)
