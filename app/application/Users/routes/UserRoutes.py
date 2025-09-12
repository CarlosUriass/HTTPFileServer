from fastapi import APIRouter
from app.application.Users.DTO.UserDTO import LoginDTO, RegisterDTO
from app.core.container import Container

container = Container()
users_controller = container.users_controller()

router = APIRouter()

@router.post("/login")
async def login(loginDTO: LoginDTO):
    """
    Endpoint para autenticación de usuarios en el sistema.
    
    Valida las credenciales del usuario (email y contraseña) y
    genera un token JWT para mantener la sesión autenticada.
    El token debe incluirse en las cabeceras de las peticiones
    posteriores para acceder a endpoints protegidos.
    
    Args:
        loginDTO: Objeto con email y contraseña del usuario
        
    Returns:
        LoginResponseDTO: Objeto con el token de acceso JWT
        
    Raises:
        HTTPException 404: Si el usuario no existe
        HTTPException 401: Si las credenciales son incorrectas
    """
    return await users_controller.login(loginDTO)

@router.post("/register")
async def register(registerDTO: RegisterDTO):
    """
    Endpoint para registro de nuevos usuarios en el sistema.
    
    Crea una nueva cuenta de usuario validando que el email y
    username sean únicos en el sistema. La contraseña se encripta
    antes de almacenarla en la base de datos. También se crea
    automáticamente el directorio personal del usuario.
    
    Args:
        registerDTO: Objeto con username, email y password del nuevo usuario
        
    Returns:
        Dict con información básica del usuario creado (id, username, email)
        
    Raises:
        HTTPException 409: Si el email o username ya están en uso
    """

    return await users_controller.register(registerDTO)