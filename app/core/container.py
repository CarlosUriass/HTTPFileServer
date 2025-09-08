from dependency_injector import containers, providers
from app.application.Files.services.FileService import FileService
from app.application.Files.controllers.FilesController import FilesController  
from app.application.Users.services.UserService import UsersService
from app.application.Users.controller.UsersController import UsersController

UPLOAD_DIR = "/Users/carlosurias/PycharmProjects/HTTPFileServer/files"

class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(packages=["app.application.Files.routes", "app.application.Users.routes"])

    # Servicio de archivos
    file_service = providers.Singleton(FileService, upload_dir=UPLOAD_DIR)

    # Controlador de archivos
    files_controller = providers.Factory(FilesController, service=file_service)


    # Servicio de usuarios
    users_service = providers.Singleton(UsersService)

    # Controlador de usuarios
    users_controller = providers.Factory(UsersController, service=users_service)


