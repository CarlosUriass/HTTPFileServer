from pydantic import BaseModel


class LoginDTO(BaseModel):
    """
    DTO para las credenciales de autenticación del usuario.
    
    Modelo de datos que define la estructura requerida para
    el proceso de login, incluyendo email y contraseña que
    serán validados contra la base de datos.
    """
    email: str  # Email del usuario registrado en el sistema
    password: str  # Contraseña en texto plano (se encriptará para validación)

class LoginResponseDTO(BaseModel):
    """
    DTO para la respuesta del proceso de autenticación exitoso.
    
    Modelo que contiene el token JWT generado después de una
    autenticación exitosa, que será utilizado para autorizar
    peticiones subsecuentes a endpoints protegidos.
    """
    access_token: str  # Token JWT para autenticación de sesión

class RegisterDTO(BaseModel):
    """
    DTO para el registro de nuevos usuarios en el sistema.
    
    Modelo que define todos los campos requeridos para crear
    una nueva cuenta de usuario, incluyendo validaciones de
    unicidad para username y email.
    """
    username: str  # Nombre de usuario único en el sistema
    email: str     # Email único del usuario
    password: str  # Contraseña que será encriptada antes del almacenamiento