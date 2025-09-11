import bcrypt
import jwt
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from app.application.Users.DTO.UserDTO import LoginDTO, LoginResponseDTO, RegisterDTO
from app.core.database import SessionLocal
from app.infraestructure.database.repositories.userRepository import UserRepository
from app.core.settings import settings

class UsersService:
    def __init__(self):
        self.db = SessionLocal()
        self.repository = UserRepository(self.db)

    def login(self, loginDTO: LoginDTO) -> LoginResponseDTO:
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
