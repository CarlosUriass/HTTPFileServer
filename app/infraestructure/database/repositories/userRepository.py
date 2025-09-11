from sqlalchemy.orm import Session
from app.application.Users.DTO.UserDTO import RegisterDTO
from app.infraestructure.database.models.userModel import UserModel
from datetime import datetime
from typing import Optional

class UserRepository:
    """
    Repositorio para la gestión de datos de usuarios en la base de datos.
    
    Esta clase maneja todas las operaciones de acceso a datos relacionadas
    con usuarios, incluyendo consultas, creaciones, actualizaciones y
    validaciones. Actúa como capa de abstracción entre la lógica de
    negocio y la base de datos.
    """
    
    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> UserModel | None:
        """
        Busca un usuario por su dirección de email.
        
        Realiza una consulta en la base de datos para encontrar un usuario
        que coincida con el email proporcionado. Utilizado principalmente
        durante el proceso de autenticación.
        
        Args:
            email: Dirección de email del usuario a buscar
            
        Returns:
            UserModel si el usuario existe, None si no se encuentra
        """
        return self.db.query(UserModel).filter(UserModel.email == email).first()
    
    def get_by_username(self, username: str) -> UserModel | None:
        """
        Busca un usuario por su nombre de usuario.
        
        Ejecuta una consulta para localizar un usuario específico por
        su username único. Útil para validaciones de unicidad y
        operaciones de archivos asociadas al usuario.
        
        Args:
            username: Nombre de usuario a buscar en la base de datos
            
        Returns:
            UserModel si el usuario existe, None si no se encuentra
        """
        return self.db.query(UserModel).filter(UserModel.username == username).first()
    
    def get_user_by_username(self, username: str) -> Optional[UserModel]:
        """
        Método alias para compatibilidad con FileService.
        
        Proporciona el mismo comportamiento que get_by_username pero
        con un nombre de método más explícito, utilizado por los
        servicios de archivos para mantener consistencia.
        
        Args:
            username: Nombre de usuario a buscar
            
        Returns:
            UserModel si existe, None en caso contrario
        """
        return self.get_by_username(username)
    
    def get_user_by_id(self, user_id: int) -> Optional[UserModel]:
        """
        Obtiene un usuario por su identificador único.
        
        Busca en la base de datos un usuario específico utilizando
        su ID primario, útil para operaciones que requieren
        identificación precisa del usuario.
        
        Args:
            user_id: Identificador único del usuario en la base de datos
            
        Returns:
            UserModel si el usuario existe, None si no se encuentra
        """
        return self.db.query(UserModel).filter(UserModel.user_id == user_id).first()
    
    def update_last_login(self, user_id: int) -> UserModel | None:
        """
        Actualiza la fecha y hora del último acceso del usuario.
        
        Modifica el campo last_login del usuario con la fecha y hora
        actual, permitiendo llevar un registro de la actividad del
        usuario en el sistema.
        
        Args:
            user_id: ID del usuario cuyo último login se actualizará
            
        Returns:
            UserModel actualizado si existe, None si no se encuentra
        """
        user = self.db.query(UserModel).filter(UserModel.user_id == user_id).first()
        if user:
            user.last_login = datetime.utcnow()
            self.db.commit()
            self.db.refresh(user)
        return user

    def register_user(self, username: str, email: str, password: str) -> UserModel:
        """
        Crea y registra un nuevo usuario en la base de datos.
        
        Inserta un nuevo usuario en la base de datos con la información
        proporcionada, asignando automáticamente la fecha de creación
        y generando un ID único para el usuario.
        
        Args:
            username: Nombre de usuario único para el nuevo usuario
            email: Dirección de email única del usuario
            password: Contraseña encriptada del usuario
            
        Returns:
            UserModel del usuario recién creado con ID asignado
        """
        new_user = UserModel(
            username=username,
            email=email,
            password=password,
            created_at=datetime.utcnow()
        )
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)
        return new_user
