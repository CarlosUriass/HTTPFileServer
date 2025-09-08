from app.application.Users.services.UserService import UsersService
from app.application.Users.DTO.UserDTO import LoginDTO, RegisterDTO

class UsersController:
    def __init__(self, service: UsersService):
        self.service = service

    async def login(self, loginDTO: LoginDTO):
        return self.service.login(loginDTO)
    
    async def register(self, registerDTO: RegisterDTO):
        return self.service.register(registerDTO)