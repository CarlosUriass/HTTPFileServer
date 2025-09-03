from dependency_injector import containers, providers
from app.application.Files.services.FileService import FileService
from app.application.Files.controllers.FilesController import FilesController  

UPLOAD_DIR = "/Users/carlosurias/PycharmProjects/HTTPFileServer/files"

class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(packages=["app.application.Files.routes"])

    # Servicio de archivos
    file_service = providers.Singleton(FileService, upload_dir=UPLOAD_DIR)

    # Controlador de archivos
    files_controller = providers.Factory(FilesController, service=file_service)
