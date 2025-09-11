from sqlalchemy.orm import Session
from app.application.Users.DTO.UserDTO import RegisterDTO
from app.infraestructure.database.models.userModel import UserModel
from datetime import datetime
from typing import Optional

class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> UserModel | None:
        return self.db.query(UserModel).filter(UserModel.email == email).first()
    
    def get_by_username(self, username: str) -> UserModel | None:
        return self.db.query(UserModel).filter(UserModel.username == username).first()
    
    def get_user_by_username(self, username: str) -> Optional[UserModel]:
        """
        Método alias para compatibilidad con FileService.
        """
        return self.get_by_username(username)
    
    def get_user_by_id(self, user_id: int) -> Optional[UserModel]:
        """
        Obtiene un usuario por su ID.
        """
        return self.db.query(UserModel).filter(UserModel.user_id == user_id).first()
    
    def update_last_login(self, user_id: int) -> UserModel | None:
        user = self.db.query(UserModel).filter(UserModel.user_id == user_id).first()
        if user:
            user.last_login = datetime.utcnow()
            self.db.commit()
            self.db.refresh(user)
        return user

    def register_user(self, username: str, email: str, password: str) -> UserModel:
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
