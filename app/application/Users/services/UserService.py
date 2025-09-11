import bcrypt
import jwt
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from app.application.Users.DTO.UserDTO import LoginDTO, LoginResponseDTO, RegisterDTO
from app.core.database import SessionLocal
from app.infraestructure.database.repositories.userRepository import UserRepository
from app.core.settings import settings

class UsersService:
    """
    Servicio de gestión de usuarios del sistema.
    
    Esta clase maneja todas las operaciones relacionadas con la autenticación
    y registro de usuarios, incluyendo validación de credenciales, encriptación
    de contraseñas, generación de tokens JWT y gestión de sesiones de usuario.
    Actúa como capa de lógica de negocio entre los controladores y el repositorio.
    """
    
    def __init__(self):
        self.db = SessionLocal()
        self.repository = UserRepository(self.db)

    def login(self, loginDTO: LoginDTO) -> LoginResponseDTO:
        """
        Autentica a un usuario y genera un token de acceso JWT.
        
        Valida las credenciales del usuario verificando el email y la contraseña
        encriptada, actualiza la fecha del último login y genera un token JWT
        con información del usuario para mantener la sesión autenticada.
        
        Args:
            loginDTO: Objeto con las credenciales del usuario (email y contraseña)
            
        Returns:
            LoginResponseDTO: Objeto con el token de acceso JWT generado
            
        Raises:
            HTTPException: Si el usuario no existe o las credenciales son incorrectas
        """
        # 1. Buscar usuario por email
        user = self.repository.get_by_email(loginDTO.email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )

        # 2. Verificar contraseña con bcrypt
        # bcrypt.checkpw requiere bytes, hash también en bytes
        if not bcrypt.checkpw(
            loginDTO.password.encode("utf-8"),
            user.password.encode("utf-8")
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Contraseña incorrecta"
            )

        # 3. Actualizar último login
        self.repository.update_last_login(user.user_id)

        # 4. Generar JWT
        payload = {
            "sub": str(user.user_id),
            "username": user.username,
            "exp": datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRATION_MINUTES),
        }
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

        # 5. Retornar DTO
        return LoginResponseDTO(access_token=token)

    def register(self, registerDTO: RegisterDTO):
        """
        Registra un nuevo usuario en el sistema.
        
        Crea una nueva cuenta de usuario validando que el email y username
        sean únicos, encripta la contraseña utilizando bcrypt y almacena
        la información del usuario en la base de datos. Incluye validaciones
        para evitar duplicados y garantizar la seguridad de las contraseñas.
        
        Args:
            registerDTO: Objeto con los datos del nuevo usuario (username, email, password)
            
        Returns:
            Dict con la información básica del usuario creado (id, username, email)
            
        Raises:
            HTTPException: Si el email o username ya están en uso
        """
        # 1. Verificar si el email ya existe
        if self.repository.get_by_email(registerDTO.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Correo electrónico en uso"
            )
        
        # 2. Verificar si el username ya existe
        if self.repository.get_by_username(registerDTO.username):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Nombre de usuario en uso"
            )

        # 3. Hashear la contraseña correctamente
        hashed_password = bcrypt.hashpw(
            registerDTO.password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")  # Guardamos como string en la DB

        # 4. Registrar usuario
        user = self.repository.register_user(
            username=registerDTO.username,
            email=registerDTO.email,
            password=hashed_password
        )

        return {
            "id": user.user_id,
            "username": user.username,
            "email": user.email
        }
