from app.application.Users.services.UserService import UsersService
from app.application.Users.DTO.UserDTO import LoginDTO, RegisterDTO

class UsersController:
    """
    Controlador para la gestión de usuarios y autenticación del sistema.
    
    Este controlador maneja todas las operaciones HTTP relacionadas con
    usuarios, incluyendo registro de nuevos usuarios y autenticación
    (login). Actúa como capa de presentación que recibe las peticiones
    HTTP y las delega al servicio correspondiente.
    """
    
    def __init__(self, service: UsersService):
        self.service = service

    async def login(self, loginDTO: LoginDTO):
        """
        Autentica a un usuario en el sistema.
        
        Recibe las credenciales del usuario desde una petición HTTP
        y las valida, generando un token de acceso JWT si la
        autenticación es exitosa.
        
        Args:
            loginDTO: Objeto con las credenciales del usuario (email y contraseña)
            
        Returns:
            LoginResponseDTO con el token de acceso JWT generado
        """
        return self.service.login(loginDTO)
    
    async def register(self, registerDTO: RegisterDTO):
        """
        Registra un nuevo usuario en el sistema.
        
        Recibe los datos de un nuevo usuario desde una petición HTTP
        y los procesa para crear una nueva cuenta, validando que no
        existan duplicados y encriptando la contraseña.
        
        Args:
            registerDTO: Objeto con los datos del nuevo usuario (username, email, password)
            
        Returns:
            Dict con la información básica del usuario creado
        """
        return self.service.register(registerDTO)